"""Print how many tokens of context this Claude Code session used in its newest request.

Usage: context_usage.py <session-id>
Prints one JSON line: {"used": <tokens>} with exit 0, or {"used": null, "code": "CONTEXT_..."} with
exit 1 when the transcript gives no trustworthy reading. It makes no model request and writes nothing.
"""
import argparse
import glob
import json
import os
import sys
import uuid

TAIL_BYTES = 2 * 1024 * 1024
USAGE_KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def transcript_path(session_id):
    session_id = str(uuid.UUID(session_id))  # a session id is a UUID; anything else is rejected
    root = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    matches = glob.glob(os.path.join(root, "projects", "*", session_id + ".jsonl"))
    if len(matches) != 1:
        raise ValueError("CONTEXT_TRANSCRIPT_NOT_FOUND")
    return matches[0]


def used_tokens(path):
    """Tokens of the newest main-conversation request.

    Rows are read newest first. A row is skipped only when it certainly holds no newer reading:
    an empty line, a subagent row, a client-written message, anything that is not an assistant
    message. Every other doubt ends the search without a value, so an older, smaller request is
    never reported in place of the newest one.
    """
    with open(path, "rb") as stream:
        stream.seek(0, os.SEEK_END)
        start = max(0, stream.tell() - TAIL_BYTES - 1)
        stream.seek(start)
        lines = stream.read().split(b"\n")
    if start:
        del lines[0]  # the byte before the tail decides: a newline leaves an empty piece, else a partial row
    for raw in reversed(lines):
        if not raw.strip():
            continue  # an empty line; there is always one after the final newline
        try:
            row = json.loads(raw)
        except ValueError:
            row = None  # cut off or damaged
        if not isinstance(row, dict):
            raise ValueError("CONTEXT_ROW_UNREADABLE")  # it may hide a newer reading
        row_type = row.get("type")
        sidechain = row.get("isSidechain", False)
        if not isinstance(row_type, str) or not row_type or not isinstance(sidechain, bool):
            raise ValueError("CONTEXT_ROW_UNREADABLE")
        if sidechain:
            continue
        if row_type == "system" and row.get("subtype") == "compact_boundary":
            # No request since the compaction. Its own count leaves out the fixed context, so it is not used.
            raise ValueError("CONTEXT_POST_COMPACTION_SAMPLE_PENDING")
        message = row.get("message")
        if row_type != "assistant":
            if isinstance(message, dict) and {"model", "usage"} <= message.keys():
                raise ValueError("CONTEXT_ROW_UNREADABLE")  # a request's payload under another row type
            continue
        if not isinstance(message, dict) or not isinstance(message.get("model"), str):
            raise ValueError("CONTEXT_SAMPLE_INVALID")
        if message["model"] == "<synthetic>":
            continue  # written by the client, not a model request
        usage = message.get("usage")
        # `type(...) is int` because True and False are ints in Python and are not counts.
        if isinstance(usage, dict) and all(type(usage.get(key)) is int and usage[key] >= 0 for key in USAGE_KEYS):
            return sum(usage[key] for key in USAGE_KEYS)
        raise ValueError("CONTEXT_SAMPLE_INVALID")
    raise ValueError("CONTEXT_SAMPLE_NOT_FOUND")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session_id")
    args = parser.parse_args()
    try:
        used = used_tokens(transcript_path(args.session_id))
    except (OSError, ValueError) as exc:
        code = str(exc) if str(exc).startswith("CONTEXT_") else "CONTEXT_UNAVAILABLE"
        print(json.dumps({"used": None, "code": code}))
        return 1
    print(json.dumps({"used": used}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
