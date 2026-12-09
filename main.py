#!/usr/bin/env python3
"""The funniest thing your phone would say — make.fun entry.

A single Python program (standard library only) that writes one line —
the phone's own verdict on its owner — to /output/entry.txt.

Gate (from the bounty rules): entry.txt must be UTF-8 text of 1 to 200
characters, not only white space.
"""

import os
import sys
import tempfile
from pathlib import Path

LINE = "I've watched you type 'I'm fine' to fourteen people today. I'm at 2%, and I'm the only one here telling the truth."

ENTRY_FILENAME = "entry.txt"
MIN_CHARS = 1
MAX_CHARS = 200
TEMP_PREFIX = ".entry-"


class EntryError(ValueError):
    """The line, or where it was written, fails the bounty gate."""


def _check_nonblank(text):
    if not text or not text.strip():
        raise EntryError("entry must not be blank")
    return text


def _check_single_line(text):
    if "\n" in text or "\r" in text:
        raise EntryError("entry must be a single line")
    return text


def _check_length(text):
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise EntryError(
            "entry must be %d-%d characters, got %d" % (MIN_CHARS, MAX_CHARS, len(text))
        )
    return text


def _gate(text):
    return _check_length(_check_single_line(_check_nonblank(text)))


def _resolve_output_dir():
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(override) if override else Path("/output")


def _cleanup_stale_temps(directory):
    for stale in directory.glob(TEMP_PREFIX + "*"):
        try:
            stale.unlink()
        except OSError:
            pass


def _create_verified_temp(directory, text):
    fd, tmp_name = tempfile.mkstemp(prefix=TEMP_PREFIX, dir=str(directory))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.chmod(tmp_path, 0o644)
    except BaseException:
        try:
            tmp_path.unlink()
        except OSError:
            pass
        raise
    return tmp_path


def _publish_temp(tmp_path, target):
    os.replace(tmp_path, target)
    return target


def publish_line(directory, filename, text):
    directory.mkdir(parents=True, exist_ok=True)
    _cleanup_stale_temps(directory)
    target = directory / filename
    tmp_path = _create_verified_temp(directory, text)
    return _publish_temp(tmp_path, target)


def main():
    line = _gate(LINE)
    target = publish_line(_resolve_output_dir(), ENTRY_FILENAME, line)
    if target.read_text(encoding="utf-8") != line:
        raise SystemExit("read-back mismatch: entry.txt does not match the line")
    print("wrote %s: %d characters, %d words" % (target, len(line), len(line.split())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
