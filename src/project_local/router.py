"""Skarva request router (Stage 1). Decides which lane a chat request belongs to.

Design (Discovery Task 4: simple deterministic rules can be enough; Design S1/S3 core flow):
- Permission is checked before any message content is decoded.
- Lanes, in order: governed (exact meeting command, fixed meeting phrase or strict JSON intent) -> external ("external:" prefix)
  -> ordinary (plain arithmetic) -> open-local (everything else, the most restricted default).
- Only the governed lane is plugged in. It is delegated UNCHANGED to the existing Bridge, which repeats
  every validation. All other lanes answer "Blocked: LANE_NOT_ENABLED_<LANE>" and make no model call.
  (Later stages: ordinary, open-local and, in Development, external are plugged in by the runner.)
- External lane (Item 7): "external: <question>" asks before sending; "confirm <6-character code>" as the
  last user message confirms. Both go to the external lane with the WHOLE conversation, so its
  confidential-marker check sees every message, not only the last one.
- Escalation offer (Item 7, 27 Nov): only when the external lane is plugged in, an open-local answer that
  says "I don't know" is followed by the external lane's offer (marker check first, allowance shown,
  one-time code). "yes <code>" goes to the external lane only if that code was issued; otherwise (e.g.
  "yes please", or no external lane, as in Production) it stays an ordinary open-local message.
- Governed text (30 Nov, owner decision): spaces at the start/end are trimmed and case is ignored. The exact
  command "meeting <id> revision <n>" keeps rule exact-meeting-command. The fixed phrases "summarise meeting <id>",
  "summarize meeting <id>" and "meeting summary <id>" (rule fixed-meeting-phrase) ask for the LATEST registered
  revision. No extra inner spaces, no trailing full stop. Free text mentioning a meeting stays OPEN_LOCAL.
- Model name (30 Nov, owner decision): only "skarva-v1" is accepted. The old name "skarva-meeting-v1" and any
  other name get "Blocked: MODEL_NAME_RETIRED ..." (HTTP 200) in EVERY lane, checked after permission and
  before routing, so nothing is classified, offered, confirmed or sent.
- Research (30 Nov, owner decisions): the fixed phrase "research <topic>" (outer spaces trimmed, any case) goes to
  lane RESEARCH, rule fixed-research-phrase, after the permission and model-name checks. The topic key is
  normalised by research.topic_key (lowercase, inner spaces collapsed, one trailing full stop removed; exact
  match only). Free text that only mentions research stays OPEN_LOCAL. Without a research lane plugged in the
  reply is LANE_NOT_ENABLED_RESEARCH and nothing is read.
- Routing policy (1 Dec, David's task; routing_policy.py): after classify(), each request gets a task type
  (GOVERNED = summary, ORDINARY = math, OPEN_LOCAL and "external:" = general_question, RESEARCH = research) and the
  owner's setting for it: local_only, ask_first or external. Fixed code, no AI deciding. The confidential marker
  (any message or context) turns external into local_only; ask_first offers already refuse on the marker. Without
  the external lane (Production) external becomes local_only. "yes/confirm <code>" is refused with
  ROUTING_POLICY_LOCAL_ONLY if the code's task is now local_only. "external" sends ONLY the typed text, never the
  meeting source, documents or earlier turns. The decision log adds task, setting and why (short codes, no text).
- 2 Dec (owner): summary with setting external first reuses an approved meeting result (Coordinator.approved_result,
  read only), the same as research; only without one does it go outside (log why=approved-reuse when reused).
  Under local_only, an "I don't know" answer gets a note that the routing policy (or the confidential marker) keeps
  the task local, instead of the older "not enabled yet" note.
- Data class (2 Dec, owner, confidentiality option D): skarva-public is the only Public class; skarva-v1 is
  Confidential. With classes on (the runner), Confidential forces local_only for every task, whatever the policy
  file says (why=confidential-class). The decision log adds class and rules (codes only).
- Anything the router cannot parse is delegated to the Bridge, so existing error behaviour is preserved.
- The decision log is append-only and stores only lane, rule, SHA-256 and byte length of the request text,
  never the text itself.
"""
import hashlib
import json
import re
import time

from .app import Blocked
from .anythingllm_bridge import Bridge, MODEL_ALIAS, MODEL_NAMES, meeting_text, model_refusal, model_class
from .meeting_coordinator import permission, parse_json
from .ordinary import calculate
from .research import topic_key
from .external import contains_marker
from .confidentiality import Classifier, system_hashes
from .routing_policy import LEGACY, LOCAL_ONLY, ASK_FIRST, EXTERNAL as POLICY_EXTERNAL, effective

ARITHMETIC = re.compile(r"(?:calc\s+)?[0-9(.\-][0-9\s.+\-*/()%]*")
CONFIRM_CODE = re.compile(r"confirm\s+[A-Za-z0-9]{6}", re.IGNORECASE)
YES_CODE = re.compile(r"yes\s+([A-Za-z0-9]{6})", re.IGNORECASE)
GOVERNED, EXTERNAL, ORDINARY, OPEN_LOCAL = "GOVERNED", "EXTERNAL", "ORDINARY", "OPEN_LOCAL"
RESEARCH = "RESEARCH"
ENABLED = frozenset({GOVERNED})
RESEARCH_WORD = "research "
LOCAL_ONLY_NOTE = {
    False: "\n\n(Skarva: the local model is not sure. The routing policy keeps this task local; nothing was offered or sent.)",
    True: "\n\n(Skarva: the local model is not sure. The confidential marker keeps this request local; nothing was offered or sent.)",
}
POLICY_TASK = {GOVERNED: "summary", ORDINARY: "math", OPEN_LOCAL: "general_question", RESEARCH: "research",
               EXTERNAL: "general_question"}


def research_topic(text):
    """Topic key for the fixed phrase "research <topic>" (30 Nov, owner decision), else None. Pure, no I/O.
    Outer spaces trimmed, case ignored, topic normalised by research.topic_key (decision R9: exact key)."""
    if not isinstance(text, str):
        return None
    lowered = text.strip(" ").lower()
    if not lowered.startswith(RESEARCH_WORD):
        return None
    try:
        return topic_key(lowered[len(RESEARCH_WORD):])
    except Blocked:
        return None


def classify(text):
    """Return (lane, rule) for the last explicit user message. Pure function, no I/O."""
    meeting = meeting_text(text)  # Exact command or one of the three fixed phrases (trim + any case).
    if meeting:
        return GOVERNED, meeting[0]
    if research_topic(text) is not None:
        return RESEARCH, "fixed-research-phrase"
    stripped = text.strip()
    if stripped.startswith("{"):
        try:
            if isinstance(parse_json(stripped.encode("utf8")), dict):
                return GOVERNED, "strict-json-intent"
        except Exception:
            pass
    if stripped.lower().startswith("external:"):
        return EXTERNAL, "external-prefix"
    if CONFIRM_CODE.fullmatch(stripped):
        return EXTERNAL, "external-confirm"
    if YES_CODE.fullmatch(stripped):
        return EXTERNAL, "external-yes"
    expression = stripped[5:] if stripped.lower().startswith("calc ") else stripped
    if ARITHMETIC.fullmatch(stripped) and re.search(r"[0-9]", expression) and re.search(r"[0-9)]\s*[+\-*/%]", expression):
        return ORDINARY, "arithmetic"
    return OPEN_LOCAL, "default-open-local"


class RouterBridge:
    def __init__(self, coordinator, *, principal, response_mode=None, log_path=None, enabled=ENABLED, open_lane=None,
                 external_lane=None, research_lane=None, policy=None, classes=False):
        self.bridge = Bridge(coordinator, principal=principal, response_mode=response_mode)
        self.open_lane = open_lane  # OpenLocalLane, only when the owner has plugged it in.
        self.external_lane = external_lane  # ExternalLane (Development: in-process fake provider).
        self.research_lane = research_lane  # ResearchLane (reuse always; offers only with its external lane).
        self.principal = principal
        self.response_mode = response_mode
        self.log_path = log_path
        self.enabled = frozenset(enabled)
        # Owner routing policy (routing_policy.load_policy in the runner). None = behaviour before 1 Dec (tests only).
        self.policy = dict(LEGACY) if policy is None else dict(policy)
        # Data class (2 Dec). True or a Classifier in the runner: the class decides first. False = before 2 Dec (older tests).
        self.classes = Classifier() if classes is True else classes

    def _log(self, lane, rule, text=None, **policy):
        if self.log_path is None:
            return
        entry = dict(policy, time=int(time.time()), lane=lane, rule=rule)
        if text is not None:
            data = text.encode("utf8")
            entry.update(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
        with open(self.log_path, "a", encoding="utf8") as log:
            log.write(json.dumps(entry, sort_keys=True) + "\n")

    def handle(self, method, route, body):
        try:
            permission(self.principal)  # Before decoding any content.
        except Blocked:
            self._log("DENIED", "permission")
            return self.bridge.handle(method, route, body)
        try:
            payload = parse_json(body)
            text = payload["messages"][-1]["content"]
            # System messages from the client (AnythingLLM: workspace prompt + uploaded-document context).
            # Used only by the open-local lane; the governed lane still receives the unchanged body.
            context = "\n\n".join(m["content"] for m in payload["messages"][:-1]
                                    if isinstance(m, dict) and m.get("role") == "system" and isinstance(m.get("content"), str))
            if payload["messages"][-1]["role"] != "user" or not isinstance(text, str):
                raise ValueError
            stream = payload.get("stream", False)
            if type(stream) is not bool:
                raise ValueError
            if self.response_mode is not None:
                stream = self.response_mode == "sse"  # Trusted configuration wins, as in the Bridge.
            model = payload["model"]
        except Exception:
            self._log("BRIDGE", "unparsed-delegated")
            return self.bridge.handle(method, route, body)
        if model not in MODEL_NAMES:  # Every lane, before routing: nothing is classified, offered or sent.
            self._log("REFUSED", "model-name-retired")
            return self._reply(model_refusal(model), {"status": "blocked", "reason": "MODEL_NAME_RETIRED",
                                                      "authority": "No approval or execution authority."}, stream)
        lane, rule = classify(text)
        escalation = EXTERNAL in self.enabled and self.external_lane is not None
        code = None
        if rule in ("external-yes", "external-confirm"):
            code = re.fullmatch(r"(?:yes|confirm)\s+([A-Za-z0-9]{6})", text.strip(), re.IGNORECASE).group(1)
            if (escalation and RESEARCH in self.enabled and self.research_lane is not None
                    and self.external_lane.code_kind(code) == "research"):
                lane, rule = RESEARCH, "research-yes"   # a code issued by a research offer
        if rule == "external-yes" and not (escalation and self.external_lane.has_code(code)):
            lane, rule = OPEN_LOCAL, "yes-without-issued-code"
        task = POLICY_TASK.get(lane)
        if code is not None and escalation and self.external_lane.code_task(code):
            task = self.external_lane.code_task(code)      # a reply to an offer: the task the offer was made for
        data_class, rules = self._data_class(model, payload["messages"], context)
        setting, why = effective(self.policy, task, marker=contains_marker(payload["messages"], context),
                                 external_running=escalation, confidential=data_class == "confidential")
        if (setting == POLICY_EXTERNAL and escalation
                and getattr(self.external_lane.provider, "simulated", False) is not True):
            setting, why = ASK_FIRST, "real-provider-needs-code"     # 2 Dec: no-code external is FAKE-only
        reuse_first = (lane == GOVERNED and setting == POLICY_EXTERNAL and lane in self.enabled
                       and self._approved_meeting(text))
        if reuse_first:
            why = "approved-reuse"
        extra = {"class": data_class, "rules": rules} if self.classes else {}  # codes only, never text
        systems = system_hashes(payload["messages"])
        if systems:
            extra["system"] = systems   # 2 Dec (A2): sha256 + bytes of each system message, never its text
        self._log(lane, rule, text, task=task, setting=setting, why=why, **extra)
        policy = dict({"task": task, "setting": setting, "why": why},
                      **{k: v for k, v in extra.items() if k != "system"})
        if lane in (EXTERNAL, RESEARCH) and code is not None and setting == LOCAL_ONLY:
            return self._reply("Blocked: ROUTING_POLICY_LOCAL_ONLY. The routing policy for " + str(task) +
                               " is local_only. Nothing sent; no automatic retry.",
                               {"status": "blocked", "reason": "ROUTING_POLICY_LOCAL_ONLY", "lane": lane, "policy": policy},
                               stream)
        if lane == EXTERNAL and setting == LOCAL_ONLY and lane in self.enabled and self.external_lane is not None:
            return self._reply("Blocked: ROUTING_POLICY_LOCAL_ONLY. The routing policy for general_question is "
                               "local_only. Nothing sent; no automatic retry.",
                               {"status": "blocked", "reason": "ROUTING_POLICY_LOCAL_ONLY", "lane": lane, "policy": policy},
                               stream)
        if (setting == POLICY_EXTERNAL and not reuse_first and lane in (GOVERNED, ORDINARY, OPEN_LOCAL) and lane in self.enabled
                and EXTERNAL in self.enabled and self.external_lane is not None):
            if self.classes and data_class != "public":                # 2 Dec: no-code external is Public-only
                return self._reply("Blocked: EXTERNAL_DIRECT_PUBLIC_ONLY. Nothing sent; no automatic retry.",
                                   {"status": "blocked", "reason": "EXTERNAL_DIRECT_PUBLIC_ONLY", "lane": EXTERNAL,
                                    "policy": policy}, stream)
            return self._direct(lane, task, text, context, payload["messages"], policy, stream)
        if lane == RESEARCH and lane in self.enabled and self.research_lane is not None:
            try:
                if rule == "research-yes":
                    answer, state = self.research_lane.confirm(code, payload["messages"], context)
                else:
                    answer, state = self.research_lane.handle(research_topic(text), payload["messages"], context,
                                                              setting=setting)
            except Blocked as error:
                return self._reply("Blocked: " + error.code + ". Nothing sent; no automatic retry.",
                                   {"status": "blocked", "reason": error.code, "lane": lane}, stream)
            except Exception:
                return self._reply("Blocked: RESEARCH_FAILURE. Nothing sent; no automatic retry.",
                                   {"status": "blocked", "reason": "RESEARCH_FAILURE", "lane": lane}, stream)
            return self._reply(answer, dict(state, lane=lane, policy=policy), stream)
        if lane in self.enabled and lane == GOVERNED:
            wire = self.bridge.handle(method, route, body)
            if setting == ASK_FIRST and escalation:
                content, state = self._bridge_state(wire)
                if state is not None and state.get("status") == "blocked":   # local route could not answer
                    return self._offer(content, text, context, payload["messages"], stream, task=task, lane=lane)
            return wire
        if lane in self.enabled and lane == ORDINARY:
            try:
                answer = calculate(text)
            except Blocked as error:
                if setting == ASK_FIRST and escalation:                       # calculator could not answer
                    return self._offer("Blocked: " + error.code + ". No AI used.", text, context, payload["messages"],
                                       stream, task=task, lane=lane)
                return self._reply("Blocked: " + error.code + ". No AI used; please check the expression.",
                                   {"status": "blocked", "reason": error.code, "lane": lane}, stream)
            return self._reply(answer, {"status": "calculated", "lane": lane, "policy": policy,
                                        "authority": "Deterministic calculation; no AI call."}, stream)
        if lane in self.enabled and lane == OPEN_LOCAL and self.open_lane is not None:
            try:
                if setting == LOCAL_ONLY:
                    answer, unsure = self.open_lane.answer_detail(text, context)
                    if unsure:
                        answer += LOCAL_ONLY_NOTE[why == "confidential-marker"]
                    unknown = False
                elif escalation and setting == ASK_FIRST:
                    answer, unknown = self.open_lane.answer_detail(text, context)
                else:
                    answer, unknown = self.open_lane.answer(text, context), False
            except Blocked as error:
                return self._reply("Blocked: " + error.code + ". No answer returned; no automatic retry.",
                                   {"status": "blocked", "reason": error.code, "lane": lane}, stream)
            except Exception:
                return self._reply("Blocked: OPEN_LOCAL_FAILURE. No answer returned; no automatic retry.",
                                   {"status": "blocked", "reason": "OPEN_LOCAL_FAILURE", "lane": lane}, stream)
            if unknown:
                return self._offer(answer, text, context, payload["messages"], stream)
            return self._reply(answer, {"status": "unchecked", "lane": lane, "policy": policy,
                                        "authority": "Unchecked local draft; grants no approval."}, stream)
        if lane in self.enabled and lane == EXTERNAL and self.external_lane is not None:
            try:
                answer, code = self.external_lane.handle(payload["messages"])
            except Blocked as error:
                return self._reply("Blocked: " + error.code + ". Nothing sent; no automatic retry.",
                                   {"status": "blocked", "reason": error.code, "lane": lane}, stream)
            except Exception:
                return self._reply("Blocked: EXTERNAL_FAILURE. Nothing sent; no automatic retry.",
                                   {"status": "blocked", "reason": "EXTERNAL_FAILURE", "lane": lane}, stream)
            if code is not None:
                return self._reply(answer, {"status": "confirmation_required", "lane": lane,
                                            "authority": "Nothing sent. Confirmation code is single-use."}, stream)
            return self._reply(answer, {"status": "unchecked", "lane": lane,
                                        "authority": "Unchecked external draft (%s provider); grants no approval." % self._provider_word()}, stream)
        return self._blocked("LANE_NOT_ENABLED_" + lane, lane, stream)

    def _provider_word(self):
        """'fake' or 'real' (4 Dec): which external provider answered, for the reply's authority note."""
        kind = getattr(self.external_lane, "provider_kind", "fake") if self.external_lane is not None else "fake"
        return "fake" if kind == "fake" else "real"

    def _data_class(self, model, messages, context):
        """('public'|'confidential'|None, [rule codes]). None when classes are off (older tests)."""
        if not self.classes:
            return None, []
        try:                                                           # change 5: any error = block
            data_class, rules = self.classes.classify(model, messages, context)
            if data_class != "public" or rules:
                return "confidential", sorted(set(rules)) or ["classifier-error"]
            return "public", []
        except Exception:
            return "confidential", ["classifier-error"]

    def _approved_meeting(self, text):
        """True only if the meeting command/phrase names a revision with an approved, reusable result. Read only."""
        try:
            found = meeting_text(text)
            if not found:
                return False
            revision = found[2] if found[2] is not None else self.bridge.coordinator.latest_revision(self.principal, found[1])
            return self.bridge.coordinator.approved_result(self.principal, found[1], revision) is True
        except Exception:
            return False

    def _direct(self, lane, task, text, context, messages, policy, stream):
        """Routing policy "external": the fake outside provider answers; no local model, calculator or meeting run."""
        try:
            answer = self.external_lane.send_direct(messages, text, context, task=task)
        except Blocked as error:
            return self._reply("Blocked: " + error.code + ". Nothing sent; no automatic retry.",
                               {"status": "blocked", "reason": error.code, "lane": EXTERNAL, "policy": policy}, stream)
        except Exception:
            return self._reply("Blocked: EXTERNAL_FAILURE. Nothing sent; no automatic retry.",
                               {"status": "blocked", "reason": "EXTERNAL_FAILURE", "lane": EXTERNAL, "policy": policy}, stream)
        return self._reply(answer, {"status": "unchecked", "lane": EXTERNAL, "policy": policy,
                                    "authority": "Unchecked external draft (%s provider); grants no approval." % self._provider_word()}, stream)

    @staticmethod
    def _bridge_state(wire):
        """(content, skarva state) from a Bridge reply in either wire format; (None, None) if not readable."""
        status, kind, data = wire
        try:
            if status != 200:
                return None, None
            if kind == "application/json":
                value = json.loads(data)
                return value["choices"][0]["message"]["content"], value.get("skarva")
            chunks = [json.loads(line[6:]) for line in data.decode().split("\n\n")
                      if line.startswith("data: {")]
            return chunks[0]["choices"][0]["delta"]["content"], chunks[-1].get("skarva")
        except Exception:
            return None, None

    def _offer(self, answer, text, context, messages, stream, task="general_question", lane=OPEN_LOCAL):
        self._log(EXTERNAL, "escalation-offer", text, task=task)
        try:
            offer, _code = self.external_lane.offer(messages, text, context, task=task)
        except Blocked as error:
            who = "the local model is not sure" if lane == OPEN_LOCAL else "the local route could not answer"
            note = ("\n\n(Skarva: " + who + ". External lane not offered: " + error.code + ". Nothing sent.)")
            return self._reply(answer + note, {"status": "unchecked" if lane == OPEN_LOCAL else "blocked", "lane": lane,
                                               "escalation": "not_offered",
                                               "reason": error.code,
                                               "authority": "Unchecked local draft; grants no approval."}, stream)
        return self._reply(answer + "\n\n" + offer, {"status": "confirmation_required", "lane": lane,
                                                     "escalation": "offered",
                                                     "authority": "Nothing sent. Confirmation code is single-use."}, stream)

    def _blocked(self, code, lane, stream):
        content = "Blocked: " + code + ". No model call made; this lane is not enabled yet."
        state = {"status": "blocked", "reason": code, "lane": lane, "authority": "No approval or execution authority."}
        return self._reply(content, state, stream)

    def _reply(self, content, state, stream):
        base = {"id": "skarva-router-" + state["status"], "created": int(time.time()), "model": MODEL_ALIAS}
        if stream:
            chunks = [dict(base, object="chat.completion.chunk", choices=[{"index": 0, "delta": {"role": "assistant", "content": content}, "finish_reason": None}]),
                      dict(base, object="chat.completion.chunk", choices=[{"index": 0, "delta": {}, "finish_reason": "stop"}], skarva=state)]
            wire = ("".join("data: " + json.dumps(c, ensure_ascii=True) + "\n\n" for c in chunks) + "data: [DONE]\n\n").encode()
            return 200, "text/event-stream", wire
        value = dict(base, object="chat.completion", choices=[{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}], skarva=state)
        return 200, "application/json", json.dumps(value, ensure_ascii=True).encode()
