"""Entry generator for the make.fun "The Dinner Table Argument Line" bounty."""

from __future__ import annotations

import os
from pathlib import Path

# Must remain a single sentence under 180 characters.
ENTRY_LINE = (
    "If you salt your food before tasting it, "
    "you are not seasoning dinner, "
    "you are announcing you make all your decisions this way."
)
MAX_CHARS = 180
OUTPUT_FILENAME = "entry.txt"


def validate_line(text: str) -> str:
    """Ensure the entry is a non-empty, single-line UTF-8 string within MAX_CHARS."""
    if "\n" in text or "\r" in text:
        raise ValueError("Entry must not contain newline or carriage return characters.")
    if not text.strip():
        raise ValueError("Entry must not be empty or whitespace-only.")
    if not (1 <= len(text) <= MAX_CHARS):
        raise ValueError(f"Entry must be 1 to {MAX_CHARS} characters; got {len(text)}.")
    text.encode("utf-8", errors="strict")
    return text


def entry_stats(line: str) -> tuple[int, int]:
    """Return the character count and word count of the entry line."""
    return len(line), len(line.split())


def output_candidates() -> list[Path]:
    """Build the ordered list of candidate output paths."""
    override_dir = os.environ.get("OUTPUT_DIR", "").strip()
    if override_dir and override_dir != "/output":
        return [Path(override_dir) / OUTPUT_FILENAME]

    # /output may be mounted read-only or unavailable in the grading sandbox,
    # so fall back to ./output and then /tmp when default writes fail.
    fallback_dirs = (
        Path("/output"),
        Path("./output"),
        Path("/tmp"),
    )
    return [directory / OUTPUT_FILENAME for directory in fallback_dirs]


def write_entry_file(line: str, candidates: list[Path]) -> Path:
    """Write line plus trailing newline to the first writable target and re-read to verify."""
    payload = f"{line}\n"
    last_err: OSError | None = None

    for target in candidates:
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(payload, encoding="utf-8", newline="\n")
            verified = target.read_text(encoding="utf-8")
        except OSError as err:
            last_err = err
            continue

        if verified != payload:
            raise RuntimeError(f"Read-back verification failed at {target}")
        return target

    raise RuntimeError(f"Unable to write {OUTPUT_FILENAME} to any target: {last_err}")


def main() -> None:
    """Validate, write, verify, and print the bounty entry line and its stats."""
    entry = validate_line(ENTRY_LINE)
    written_path = write_entry_file(entry, output_candidates())
    char_count, word_count = entry_stats(entry)
    print(entry)
    print(f"Character count: {char_count}")
    print(f"Word count: {word_count}")
    print(f"Output path: {written_path}")


if __name__ == "__main__":
    main()
