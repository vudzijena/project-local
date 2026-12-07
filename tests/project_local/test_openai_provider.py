"""Real OpenAI provider (4 Dec 2026, David) with a MOCKED HTTPS connection: no network, no key, no cost.
Checks: one request per call, no retry, only the question is sent, the key never appears in errors or repr,
error bodies are not copied, the model check uses exactly one GET /v1/models, usage tokens are read."""
import json
import unittest

from src.project_local.openai_provider import OpenAIProvider, OpenAIError, HOST, PORT, MAX_OUTPUT_TOKENS

KEY = "sk-test-NEVER-PRINT-0123456789"


class FakeResponse:
    def __init__(self, status, body):
        self.status, self._body = status, body

    def read(self):
        return self._body


class FakeConnection:
    """Records every request; replies from a queue. One entry in `log` per request."""
    def __init__(self, replies, log, fail=False):
        self.replies, self.log, self.fail = replies, log, fail

    def request(self, method, path, body=None, headers=None):
        if self.fail:
            raise OSError("network down " + KEY)            # even if an error carried the key, it must not leak
        self.log.append({"method": method, "path": path, "body": json.loads(body) if body else None, "headers": headers})

    def getresponse(self):
        status, value = self.replies.pop(0)
        return FakeResponse(status, value if isinstance(value, bytes) else json.dumps(value).encode())

    def close(self):
        pass


def chat_reply(text="Canberra.", usage=None):
    return {"choices": [{"message": {"role": "assistant", "content": text}}],
            "usage": usage if usage is not None else {"prompt_tokens": 14, "completion_tokens": 3, "total_tokens": 17}}


class ProviderTests(unittest.TestCase):
    def provider(self, replies, fail=False, model="gpt-4o-mini"):
        self.log = []
        return OpenAIProvider(KEY, model, connect=lambda: FakeConnection(replies, self.log, fail))

    def test_is_real_and_labelled_with_model(self):
        p = self.provider([])
        self.assertIs(p.simulated, False)
        self.assertEqual(p.kind, "openai")
        self.assertEqual(p.label, "UNCHECKED EXTERNAL ANSWER (OpenAI gpt-4o-mini):\n\n")
        self.assertNotIn(KEY, repr(p)); self.assertNotIn(KEY, str(vars(p).get("model")))

    def test_one_post_with_only_the_question_and_usage_read(self):
        p = self.provider([(200, chat_reply())])
        self.assertEqual(p("What is the capital city of Australia?"), "Canberra.")
        self.assertEqual(len(self.log), 1)
        sent = self.log[0]
        self.assertEqual((sent["method"], sent["path"]), ("POST", "/v1/chat/completions"))
        self.assertEqual(sent["body"], {"model": "gpt-4o-mini", "max_completion_tokens": MAX_OUTPUT_TOKENS,
                                        "messages": [{"role": "user", "content": "What is the capital city of Australia?"}]})
        self.assertEqual(sent["headers"]["Authorization"], "Bearer " + KEY)   # key only in the header
        self.assertEqual(p.last_usage, {"prompt_tokens": 14, "completion_tokens": 3, "total_tokens": 17})
        self.assertEqual(p.calls, 1)

    def test_http_error_is_one_attempt_no_retry_and_body_not_copied(self):
        body = {"error": {"message": "Incorrect API key provided: sk-tes*****6789"}}
        for status in (401, 429, 500):
            with self.subTest(status=status):
                p = self.provider([(status, body), (200, chat_reply())])
                with self.assertRaises(OpenAIError) as caught:
                    p("2+3")
                self.assertEqual(caught.exception.code, "OPENAI_HTTP_%d" % status)
                self.assertEqual(len(self.log), 1)                           # no retry
                self.assertNotIn("sk-", str(caught.exception))
                self.assertNotIn("Incorrect", str(caught.exception))

    def test_connection_failure_hides_original_error(self):
        p = self.provider([], fail=True)
        with self.assertRaises(OpenAIError) as caught:
            p("2+3")
        self.assertEqual(caught.exception.code, "OPENAI_CONNECTION_FAILED")
        self.assertIsNone(caught.exception.__cause__)
        self.assertTrue(caught.exception.__suppress_context__)
        self.assertNotIn(KEY, str(caught.exception))

    def test_bad_or_empty_reply_refused(self):
        for reply, code in (((200, b"not json"), "OPENAI_BAD_REPLY"), ((200, {"choices": []}), "OPENAI_BAD_REPLY"),
                            ((200, chat_reply("  ")), "OPENAI_EMPTY_ANSWER")):
            with self.subTest(code=code):
                with self.assertRaises(OpenAIError) as caught:
                    self.provider([reply])("2+3")
                self.assertEqual(caught.exception.code, code)

    def test_model_check_is_one_get_models(self):
        listing = {"data": [{"id": "gpt-4o-mini"}, {"id": "gpt-4.1-mini"}]}
        p = self.provider([(200, listing)])
        self.assertEqual(p.check_model(), "gpt-4o-mini")
        self.assertEqual([(x["method"], x["path"], x["body"]) for x in self.log], [("GET", "/v1/models", None)])
        self.assertEqual(p.calls, 0)                                         # not a chat call

    def test_model_check_refuses_unknown_model_or_bad_key(self):
        p = self.provider([(200, {"data": [{"id": "gpt-4.1-mini"}]})])
        with self.assertRaises(OpenAIError) as caught:
            p.check_model()
        self.assertEqual(caught.exception.code, "OPENAI_MODEL_NOT_AVAILABLE")
        p = self.provider([(401, {"error": {"message": "Incorrect API key provided: sk-tes*****6789"}})])
        with self.assertRaises(OpenAIError) as caught:
            p.check_model()
        self.assertEqual(caught.exception.code, "OPENAI_HTTP_401")

    def test_missing_settings_refused(self):
        for key, model in (("", "gpt-4o-mini"), (KEY, ""), (None, None)):
            with self.assertRaises(OpenAIError):
                OpenAIProvider(key, model)

    def test_default_connection_targets_only_api_openai_com_443(self):
        self.assertEqual((HOST, PORT), ("api.openai.com", 443))


if __name__ == "__main__":
    unittest.main()
