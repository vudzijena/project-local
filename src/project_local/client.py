"""Deterministic substitute. Live transport is separate and explicitly selected."""

MODEL = "qwen3:4b"
SETTINGS = {"num_ctx": 4096, "num_gpu": 0, "temperature": 0, "num_predict": 768}


class SubstituteClient:
    """Deterministic teaching fixture, not evidence of model quality."""

    name = "substitute-local-model"
    deadline_seconds = 60

    def summarize(self, source):
        return {
            "text": (
                "# Meeting summary (SUBSTITUTE CLIENT)\n\n"
                "- Maya approved a workshop budget of 400 units.\n"
                "- Leo will draft invitations by 20 October 2026.\n"
                "- The venue is undecided; the booking owner is unassigned.\n"
                "- The next meeting is 22 October 2026.\n"
            ),
            "usage": None,
        }
