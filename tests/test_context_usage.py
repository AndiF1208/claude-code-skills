import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "context-handoff"))
import context_usage  # noqa: E402

USAGE = {"input_tokens": 10, "cache_creation_input_tokens": 20, "cache_read_input_tokens": 30, "output_tokens": 5}


def assistant(usage=USAGE, model="claude-x", **extra):
    return {"type": "assistant", "message": {"model": model, "usage": usage}, **extra}


class UsedTokensTest(unittest.TestCase):
    def run_rows(self, *rows):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            for row in rows:
                f.write(row if isinstance(row, str) else json.dumps(row))
                f.write("\n")
        self.addCleanup(os.unlink, f.name)
        return context_usage.used_tokens(f.name)

    def assertCode(self, code, *rows):
        with self.assertRaises(ValueError) as ctx:
            self.run_rows(*rows)
        self.assertEqual(str(ctx.exception), code)

    def test_newest_assistant_row_is_summed(self):
        old = assistant({**USAGE, "input_tokens": 1})
        self.assertEqual(self.run_rows(old, assistant(), {"type": "user", "message": {"content": "hi"}}), 65)

    def test_sidechain_and_synthetic_rows_are_skipped(self):
        side = assistant({**USAGE, "input_tokens": 999}, isSidechain=True)
        synthetic = assistant(model="<synthetic>")
        self.assertEqual(self.run_rows(assistant(), side, synthetic), 65)

    def test_compaction_boundary_gives_no_reading(self):
        self.assertCode("CONTEXT_POST_COMPACTION_SAMPLE_PENDING",
                        assistant(), {"type": "system", "subtype": "compact_boundary"})

    def test_damaged_row_gives_no_reading(self):
        self.assertCode("CONTEXT_ROW_UNREADABLE", assistant(), '{"type": "assist')

    def test_boolean_is_not_a_count(self):
        self.assertCode("CONTEXT_SAMPLE_INVALID", assistant({**USAGE, "output_tokens": True}))

    def test_no_assistant_row(self):
        self.assertCode("CONTEXT_SAMPLE_NOT_FOUND", {"type": "user", "message": {"content": "hi"}})

    def test_session_id_must_be_a_uuid(self):
        with self.assertRaises(ValueError):
            context_usage.transcript_path("../../etc/passwd")


if __name__ == "__main__":
    unittest.main()
