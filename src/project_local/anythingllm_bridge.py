"""Pure AnythingLLM Generic OpenAI wire adapter. No sockets, listener or provider."""
import json
import time
import re
from .app import Blocked
from .meeting_coordinator import permission, parse_json, fail, WIRE_LIMIT, intent_identity

MODEL_ALIAS = "skarva-v1"
RETIRED_ALIAS = "skarva-meeting-v1"  # Renamed 30 Nov 2026 (owner decision): refused, no transition period.
# 2 Dec 2026 (owner, confidentiality option D): two accepted names = two data classes. skarva-public is the ONLY
# Public class; skarva-v1 (and any other name, which is refused anyway) is Confidential.
PUBLIC_ALIAS = "skarva-public"
MODEL_NAMES = (MODEL_ALIAS, PUBLIC_ALIAS)


def model_class(name):
    """'public' only for skarva-public; everything else (skarva-v1, unknown, not a string) is 'confidential'."""
    return "public" if name == PUBLIC_ALIAS else "confidential"


def models_list():
    """GET /v1/models body (OpenAI format). Lists only the accepted names."""
    return {"object": "list", "data": [{"id": name, "object": "model", "created": 0, "owned_by": "skarva",
                                        "skarva_class": model_class(name)} for name in MODEL_NAMES]}


_ID = r"([a-z][a-z0-9-]{0,47})"
COMMAND = re.compile(r"meeting " + _ID + r" revision ([1-9][0-9]{0,4})")
PHRASE = re.compile(r"(?:summarise meeting|summarize meeting|meeting summary) " + _ID)


def meeting_text(text):
    """Governed meeting text (30 Nov 2026, owner decision, change (c)). Pure, no I/O.

    Spaces at the start or end are trimmed and capital letters are ignored (ASCII text only); nothing else is
    tolerated (no extra inner spaces, no trailing full stop). Returns (rule, source_id, revision) or None.
    - "meeting <id> revision <n>"                                      -> exact-meeting-command, revision n
    - "summarise meeting <id>" / "summarize meeting <id>" / "meeting summary <id>"
                                                                       -> fixed-meeting-phrase, revision None
      (None = the LATEST registered revision, looked up by the coordinator at request time).
    """
    if not isinstance(text, str) or not text.isascii():
        return None
    text = text.strip(" ").lower()
    found = COMMAND.fullmatch(text)
    if found:
        return "exact-meeting-command", found[1], int(found[2])
    found = PHRASE.fullmatch(text)
    if found:
        return "fixed-meeting-phrase", found[1], None
    return None


def model_refusal(name):
    """Plain message for a refused model name. Never echoes a client-supplied name other than the old one."""
    if name == RETIRED_ALIAS:
        said = "The model name " + RETIRED_ALIAS + " was renamed to " + MODEL_ALIAS + "."
    else:
        said = ("This model name is not accepted; the Skarva model names are " + MODEL_ALIAS + " (confidential) and " +
                PUBLIC_ALIAS + " (public).")
    return ("Blocked: MODEL_NAME_RETIRED. " + said + " Change the model name in AnythingLLM to " + MODEL_ALIAS +
            ". Nothing was processed; no automatic retry.")


class Bridge:
    """Principal is trusted connector configuration, never a message/user field.

    Only an isolated, later reviewed single-operator frontend may bind this route.
    This class does not implement authentication or enable a runtime listener.
    """
    def __init__(self, coordinator, *, principal, response_mode=None):
        if response_mode not in (None, "json", "sse"):
            raise ValueError("Trusted response mode must be json or sse.")
        self.coordinator = coordinator
        self.principal = principal
        # Caller-configured wire contract; never infer denial framing by reading
        # an unauthorized body. None preserves legacy authorized auto-detection.
        self.response_mode = response_mode

    def handle(self, method, route, body):
        streaming = self.response_mode == "sse"
        refused_model = None
        try:
            permission(self.principal)  # Before decoding content or touching store.
            if (method, route) != ("POST", "/v1/chat/completions"):
                fail("CONNECTOR_ROUTE_REJECTED")
            if not isinstance(body, bytes) or not 0 < len(body) <= WIRE_LIMIT:
                fail("CONNECTOR_BODY_LIMIT")
            payload = parse_json(body)
            if not isinstance(payload, dict) or not {"model", "messages"} <= set(payload):
                fail("CONNECTOR_FIELDS_REQUIRED")
            if set(payload) - {"model", "messages", "stream", "temperature", "max_tokens", "stream_options"}:
                fail("TOOLS_OR_OVERRIDE_REJECTED")
            if payload["model"] not in MODEL_NAMES:
                refused_model = payload["model"]
                fail("MODEL_NAME_RETIRED")
            if type(payload.get("stream", False)) is not bool:
                fail("CONNECTOR_MODEL_OR_STREAM_REJECTED")
            requested_stream = payload.get("stream", False)
            if self.response_mode is not None and requested_stream != streaming:
                fail("CONNECTOR_RESPONSE_MODE_MISMATCH")
            streaming = requested_stream
            if "temperature" in payload and (type(payload["temperature"]) not in (int, float) or not 0 <= payload["temperature"] <= 2):
                fail("CONNECTOR_OPTIONS_REJECTED")
            if "max_tokens" in payload and (type(payload["max_tokens"]) is not int or not 1 <= payload["max_tokens"] <= 4096):
                fail("CONNECTOR_OPTIONS_REJECTED")
            if "stream_options" in payload and (not isinstance(payload["stream_options"], dict)
                    or set(payload["stream_options"]) != {"include_usage"}
                    or payload["stream_options"]["include_usage"] is not True):
                fail("CONNECTOR_OPTIONS_REJECTED")
            messages = payload["messages"]
            if not isinstance(messages, list) or not 1 <= len(messages) <= 32:
                fail("CONNECTOR_MESSAGES_REJECTED")
            for message in messages:
                if (not isinstance(message, dict) or set(message) != {"role", "content"}
                        or message["role"] not in ("system", "assistant", "user")
                        or not isinstance(message["content"], str) or len(message["content"].encode("utf8")) > 8192):
                    fail("ATTACHMENTS_TOOLS_OR_MESSAGES_REJECTED")
            if messages[-1]["role"] != "user":
                fail("EXPLICIT_USER_INTENT_REQUIRED")
            # Ignore prior system/assistant/user history as authority; use only the
            # last explicit typed intent. None of it is sent to a model.
            command = meeting_text(messages[-1]["content"])
            if command and command[2] is None:  # Fixed phrase: latest registered revision, read now.
                command = command[:2] + (self.coordinator.latest_revision(self.principal, command[1]),)
            intent = ({"workflow": "meeting-summary", "source_id": command[1], "revision": command[2]}
                      if command else parse_json(messages[-1]["content"]))
            required = {"workflow", "source_id", "revision"}
            if (not isinstance(intent, dict) or not required <= set(intent)
                    or set(intent) - required - {"request_id"} or intent["workflow"] != "meeting-summary"):
                fail("EXACT_MEETING_INTENT_REQUIRED")
            # Ordinary users need no UUID/module/release name. The backend derives
            # a stable persisted intent identity for this registered source/revision.
            identifier = intent.get("request_id", intent_identity(self.principal, intent["source_id"], intent["revision"]))
            result = self.coordinator.request(self.principal, identifier, intent["source_id"], intent["revision"])
            content = result["artifact"]  # Checked complete bytes; never stream raw model tokens.
            state = {"status": result["status"], "request_id": result["id"],
                     "artifact_sha256": result["artifact_sha256"], "mode": result["mode"],
                     "authority": "Output grants no approval; coordinator record is authoritative.",
                     "application_ai_calls": result["action_dispatches"],
                     "measurement": result["measurement"], "result_dispatches": result["dispatches"],
                     "result_responses": result["responses"]}
            identity = "skarva-" + result["id"]
        except Blocked as error:
            content = (model_refusal(refused_model) if error.code == "MODEL_NAME_RETIRED"
                       else "Blocked: " + error.code + ". No protected content returned; no automatic retry.")
            state = {"status": "blocked", "reason": error.code, "authority": "No approval or execution authority."}
            identity = "skarva-blocked"
        except Exception:
            content = "Blocked: CONNECTOR_FAILURE. Preserve state; no automatic retry."
            state = {"status": "blocked", "reason": "CONNECTOR_FAILURE", "authority": "No approval or execution authority."}
            identity = "skarva-blocked"
        base = {"id": identity, "created": int(time.time()), "model": MODEL_ALIAS}
        if streaming:
            chunks = [dict(base, object="chat.completion.chunk", choices=[{"index": 0, "delta": {"role": "assistant", "content": content}, "finish_reason": None}]),
                      dict(base, object="chat.completion.chunk", choices=[{"index": 0, "delta": {}, "finish_reason": "stop"}], skarva=state)]
            wire = ("".join("data: " + json.dumps(chunk, ensure_ascii=True) + "\n\n" for chunk in chunks) + "data: [DONE]\n\n").encode()
            content_type = "text/event-stream"
        else:
            value = dict(base, object="chat.completion", choices=[{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}], skarva=state)
            wire = json.dumps(value, ensure_ascii=True).encode()
            content_type = "application/json"
        if len(wire) > WIRE_LIMIT:
            wire = b'{"error":{"code":"CONNECTOR_OUTPUT_LIMIT"}}'
            return 413, "application/json", wire
        # Application denials use a terminal compatible response (not a retryable
        # SDK transport error). No token usage numbers are fabricated.
        return 200, content_type, wire
