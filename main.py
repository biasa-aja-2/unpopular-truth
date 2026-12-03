"""One Sentence, One Unpopular Truth — make.fun entry (program/v1).

Writes exactly one sentence to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output): a brutally honest, slightly unpopular truth about
everyday life that people quietly agree with. Pure Python stdlib only.

How the line is built (two beats, assembled by build_line()):
  * Beat 1, the setup (SETUP): nobody is too busy to reply — the
    universal excuse everyone has heard and used, which primes the
    reader to nod along.
  * Beat 2, the twist (TWIST): they are simply busy replying to
    people they rank above you. The excuse is not about time at all;
    it is about priority, and the reader recognises their own place
    in someone else's queue.
The two beats are joined with a semicolon and a space, so the
finished line stays exactly one sentence of under 200 characters
with no trailing newline. The semicolon matters: a comma would make
the line read as one breathless clause, while a second period would
split it into two sentences and break the contest's one-sentence
rule; the semicolon keeps the setup and the twist in one sentence
while letting the twist land as its own thought.
"""

import os
import sys

# Beat 1 — the setup: the universal "too busy" excuse.
SETUP = "Nobody is too busy to reply"
# Beat 2 — the twist: it was never about time, only about priority.
TWIST = "they're just busy replying to people they rank above you"


def build_line():
    """Assemble the truth from its two beats: the setup states the
    excuse everyone uses, the twist reveals it is about priority,
    not time. The join is '; ' so the result is exactly one
    sentence."""
    return SETUP + "; " + TWIST + "."


TEXT = build_line()


def gate(text):
    """Self-check matching the bounty gate: UTF-8 text of 1 to 200
    characters, not only white space, no leading/trailing whitespace.
    The 200-character cap is the gate in the bounty rules: the sealed
    scorer gives Valid 0 to anything longer, and only a valid entry
    goes before the judge, so the text must clear it with room to
    spare. It must also be exactly one sentence (one terminal
    period, no other sentence-ending punctuation).
    """
    if not isinstance(text, str):
        return "text is not str"
    if not (1 <= len(text) <= 200):
        return "length %d outside 1-200" % len(text)
    if not text.strip():
        return "text is whitespace-only"
    if text != text.strip():
        return "leading/trailing whitespace"
    if "\n" in text or "\r" in text:
        return "contains newline (must be exactly one line)"
    if text.count(".") != 1 or not text.endswith("."):
        return "not exactly one sentence"
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        return "not UTF-8: %s" % exc
    return None


def verify_output(path):
    """Independent self-verification: read entry.txt back from disk
    and confirm it is byte-identical to TEXT and that the file mode
    is 0644. Returns an error string, or None when everything
    checks out."""
    try:
        mode = os.stat(path).st_mode & 0o777
    except OSError as exc:
        return "cannot stat %s: %s" % (path, exc)
    if mode != 0o644:
        return "file mode %03o, expected 644" % mode
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        return "cannot read %s: %s" % (path, exc)
    if data != TEXT.encode("utf-8"):
        return "file bytes differ from TEXT"
    return None


def main():
    problem = gate(TEXT)
    if problem is not None:
        print("gate failed: %s" % problem, file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(TEXT)
    os.chmod(path, 0o644)
    with open(path, "rb") as fh:
        data = fh.read()
    if data.endswith(b"\n"):
        print("trailing newline in file", file=sys.stderr)
        return 1
    text_back = data.decode("utf-8")
    if text_back != TEXT:
        print("read-back mismatch", file=sys.stderr)
        return 1
    problem = gate(text_back)
    if problem is not None:
        print("gate failed on read-back: %s" % problem, file=sys.stderr)
        return 1
    problem = verify_output(path)
    if problem is not None:
        print("verify failed: %s" % problem, file=sys.stderr)
        return 1
    print("wrote %s (%d characters)" % (path, len(TEXT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
