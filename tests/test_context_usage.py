import fnmatch
import io
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "context-handoff"))
import context_usage  # noqa: E402

USAGE = {"input_tokens": 10, "cache_creation_input_tokens": 20, "cache_read_input_tokens": 30, "output_tokens": 5}


def assistant(usage=USAGE, model="claude-x", **extra):
    return {"type": "assistant", "message": {"model": model, "usage": usage}, **extra}


def transcript(*rows):
    return b"".join((r if isinstance(r, str) else json.dumps(r)).encode() + b"\n" for r in rows)


class UsedTokensTest(unittest.TestCase):
    def used(self, data):
        # In memory: the tests write no files and run in a read-only sandbox.
        with mock.patch("builtins.open", return_value=io.BytesIO(data)):
            return context_usage.used_tokens("transcript.jsonl")

    def assertCode(self, code, data):
        with self.assertRaises(ValueError) as ctx:
            self.used(data)
        self.assertEqual(str(ctx.exception), code)

    def test_newest_assistant_row_is_summed(self):
        old = assistant({**USAGE, "input_tokens": 1})
        self.assertEqual(self.used(transcript(old, assistant(), {"type": "user", "message": {"content": "hi"}})), 65)

    def test_sidechain_and_synthetic_rows_are_skipped(self):
        side = assistant({**USAGE, "input_tokens": 999}, isSidechain=True)
        self.assertEqual(self.used(transcript(assistant(), side, assistant(model="<synthetic>"))), 65)

    def test_compaction_boundary_gives_no_reading(self):
        self.assertCode("CONTEXT_POST_COMPACTION_SAMPLE_PENDING",
                        transcript(assistant(), {"type": "system", "subtype": "compact_boundary"}))

    def test_damaged_row_gives_no_reading(self):
        self.assertCode("CONTEXT_ROW_UNREADABLE", transcript(assistant(), '{"type": "assist'))

    def test_boolean_is_not_a_count(self):
        self.assertCode("CONTEXT_SAMPLE_INVALID", transcript(assistant({**USAGE, "output_tokens": True})))

    def test_no_assistant_row(self):
        self.assertCode("CONTEXT_SAMPLE_NOT_FOUND", transcript({"type": "user", "message": {"content": "hi"}}))

    def test_newest_reading_before_a_large_row(self):
        large = {"type": "user", "message": {"content": "x" * (2 * 1024 * 1024 + 1)}}
        self.assertEqual(self.used(transcript(assistant(), large)), 65)

    def test_deeply_nested_row_gives_no_reading(self):
        self.assertCode("CONTEXT_ROW_UNREADABLE", transcript(assistant(), "[" * 200000 + "]" * 200000))

    def test_config_root_is_not_a_pattern(self):
        name = "/projects/p/12345678-1234-1234-1234-123456789abc.jsonl"
        paths = ["/cfg1" + name, "/cfg[1]" + name]
        with mock.patch.dict(os.environ, CLAUDE_CONFIG_DIR="/cfg[1]"), \
                mock.patch("glob.glob", lambda pattern: fnmatch.filter(paths, pattern)):
            self.assertEqual(context_usage.transcript_path(name[-42:-6]), paths[1])

    def test_session_id_must_be_a_uuid(self):
        with self.assertRaises(ValueError):
            context_usage.transcript_path("../../etc/passwd")


if __name__ == "__main__":
    unittest.main()
