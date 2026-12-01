"""Entry generator for The Dinner Table Argument Line bounty."""

from __future__ import annotations

import os
from pathlib import Path

ENTRY_LINE = (
    "If you salt your food before tasting it, "
    "you are not seasoning dinner, "
    "you are announcing you make all your decisions this way."
)


def validate_entry(line: str) -> str:
    """Validate that the entry is a non-empty single-line UTF-8 string up to 180 chars."""
    if "\n" in line or "\r" in line:
        raise ValueError("Entry must be a single line without newline or carriage return characters.")
    if not line.strip():
        raise ValueError("Entry must not be empty or whitespace-only.")
    if not (1 <= len(line) <= 180):
        raise ValueError(f"Entry length must be between 1 and 180 characters, got {len(line)}.")
    line.encode("utf-8", errors="strict")
    return line


def candidate_paths() -> list[Path]:
    """Return ordered candidate output file paths."""
    env_dir = os.environ.get("OUTPUT_DIR", "").strip()
    if env_dir and env_dir != "/output":
        return [Path(env_dir) / "entry.txt"]
    return [
        Path("/output/entry.txt"),
        Path("./output/entry.txt"),
        Path("/tmp/entry.txt"),
    ]


def write_and_verify(line: str, paths: list[Path]) -> Path:
    """Write the entry plus a trailing newline to the first writable path and verify it."""
    expected = f"{line}\n"
    last_error: OSError | None = None

    for path in paths:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected, encoding="utf-8", newline="\n")
            actual = path.read_text(encoding="utf-8")
        except OSError as exc:
            last_error = exc
            continue

        if actual != expected:
            raise RuntimeError(f"Verification failed for {path}: content mismatch.")
        return path

    raise RuntimeError(f"Failed to write entry to any candidate path: {last_error}")


def main() -> None:
    """Validate, write, verify, and print the bounty entry."""
    line = validate_entry(ENTRY_LINE)
    output_path = write_and_verify(line, candidate_paths())
    print(line)
    print(f"Character count: {len(line)}")
    print(f"Verified output: {output_path}")


if __name__ == "__main__":
    main()
