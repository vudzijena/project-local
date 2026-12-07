"""Real OpenAI provider for the external lane (4 Dec 2026, David). Development/Testing only (runner start guard).

- Standard library only (http.client + ssl + json); no new package.
- Exactly ONE HTTPS request per call, no retry: GET /v1/models once at start (check_model), and one
  POST /v1/chat/completions per admitted send (__call__). It connects only to api.openai.com:443, so the runner's
  outbound guard can allow that one address in openai mode and nothing else.
- The API key is held in memory only. It is never printed, logged, put in an exception message or returned.
  Error replies from OpenAI are NOT copied into messages (a 401 body can quote part of the key); only the HTTP
  status code and a fixed reason code are kept.
- Only the question text is sent, as ONE user message. No system prompt, no earlier turns, no documents.
- After each call, last_usage holds the token counts from the API "usage" field (numbers only).
"""
import http.client
import json
import ssl

HOST = "api.openai.com"
PORT = 443
TIMEOUT_SECONDS = 60
MAX_OUTPUT_TOKENS = 500             # owner decision 4 Dec 2026: cost bound per answer (R11)


class OpenAIError(Exception):
    """Fixed reason code only; never holds the key or response text."""
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def _connect():
    return http.client.HTTPSConnection(HOST, PORT, timeout=TIMEOUT_SECONDS, context=ssl.create_default_context())


class OpenAIProvider:
    simulated = False
    kind = "openai"

    def __init__(self, api_key, model, *, connect=_connect):
        if not api_key or not model:
            raise OpenAIError("OPENAI_SETTINGS_MISSING")
        self._key = api_key
        self.model = model
        self._connect = connect
        self.calls = 0
        self.last_usage = None

    def __repr__(self):                       # never shows the key
        return "OpenAIProvider(model=%r)" % self.model

    label = property(lambda self: "UNCHECKED EXTERNAL ANSWER (OpenAI %s):\n\n" % self.model)
    display = property(lambda self: "OpenAI %s, a real paid service" % self.model)

    def _request(self, method, path, body=None):
        headers = {"Authorization": "Bearer " + self._key, "Accept": "application/json"}
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf8")
            headers["Content-Type"] = "application/json"
        conn = self._connect()
        try:
            conn.request(method, path, body=data, headers=headers)
            response = conn.getresponse()
            status, raw = response.status, response.read()
        except OpenAIError:
            raise
        except Exception:
            raise OpenAIError("OPENAI_CONNECTION_FAILED") from None
        finally:
            try:
                conn.close()
            except Exception:
                pass
        if status != 200:
            raise OpenAIError("OPENAI_HTTP_%d" % status)
        try:
            return json.loads(raw)
        except Exception:
            raise OpenAIError("OPENAI_BAD_REPLY") from None

    def check_model(self):
        """One GET /v1/models. Returns the model id if this key can use it; raises OpenAIError otherwise."""
        listing = self._request("GET", "/v1/models")
        try:
            ids = {item["id"] for item in listing["data"]}
        except Exception:
            raise OpenAIError("OPENAI_BAD_REPLY") from None
        if self.model not in ids:
            raise OpenAIError("OPENAI_MODEL_NOT_AVAILABLE")
        return self.model

    def __call__(self, prompt):
        """One POST /v1/chat/completions with ONLY the prompt as a user message. No retry."""
        self.calls += 1
        self.last_usage = None
        reply = self._request("POST", "/v1/chat/completions", {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_completion_tokens": MAX_OUTPUT_TOKENS,
        })
        usage = reply.get("usage") if isinstance(reply, dict) else None
        if isinstance(usage, dict):
            self.last_usage = {k: usage[k] for k in ("prompt_tokens", "completion_tokens", "total_tokens")
                               if isinstance(usage.get(k), int)}
        try:
            text = reply["choices"][0]["message"]["content"]
        except Exception:
            raise OpenAIError("OPENAI_BAD_REPLY") from None
        if not isinstance(text, str) or not text.strip():
            raise OpenAIError("OPENAI_EMPTY_ANSWER")
        return text
