"""Reflow plain-text SRT captions without changing their cue times."""

import argparse
from pathlib import Path
import re
import sys
import textwrap


CUE_BREAK = re.compile(r"\n[ \t]*\n(?:[ \t]*\n)*")
TIMESTAMP = r"[0-9]{2,}:[0-5][0-9]:[0-5][0-9],[0-9]{3}"
TIMING = re.compile(rf"({TIMESTAMP})[ \t]+-->[ \t]+({TIMESTAMP})")


def milliseconds(timestamp: str) -> int:
    hours, minutes, seconds, fraction = re.split("[:,]", timestamp)
    return ((int(hours) * 60 + int(minutes)) * 60 + int(seconds)) * 1000 + int(fraction)


def reflow(source: str, width: int, max_lines: int) -> str:
    if not source.strip():
        return ""

    wrapper = textwrap.TextWrapper(
        width=width, break_long_words=False, break_on_hyphens=False
    )
    cues = []
    for position, block in enumerate(CUE_BREAK.split(source.strip("\n")), 1):
        lines = block.split("\n")
        if len(lines) < 3 or not re.fullmatch(r"[0-9]+", lines[0].strip()):
            raise ValueError(f"cue {position}: expected index, timing and caption text")
        index, timing, *body = lines
        match = TIMING.fullmatch(timing.strip())
        if not match or milliseconds(match[1]) >= milliseconds(match[2]):
            raise ValueError(f"cue {index.strip()}: invalid timing")
        words = " ".join(" ".join(body).split())
        if not words or "<" in words or ">" in words or "{\\" in words:
            raise ValueError(f"cue {index.strip()}: expected nonempty plain text")
        wrapped = wrapper.wrap(words)
        if len(wrapped) > max_lines or any(len(line) > width for line in wrapped):
            raise ValueError(
                f"cue {index.strip()}: cannot fit in {max_lines} lines of {width} characters "
                "without splitting words or changing cue times"
            )
        cues.append("\n".join((index, timing, *wrapped)))

    return "\n\n".join(cues) + "\n"


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 SRT file")
    parser.add_argument("--width", type=positive_int, default=42)
    parser.add_argument("--max-lines", type=positive_int, default=2)
    args = parser.parse_args()
    try:
        result = reflow(args.input.read_text(encoding="utf-8-sig"), args.width, args.max_lines)
    except (OSError, ValueError) as error:
        parser.exit(1, f"caption-reflow: {error}\n")
    sys.stdout.buffer.write(result.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
