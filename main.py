#!/usr/bin/env python3
"""One-line excuse from a toaster that burned breakfast.

The entry is deliberately kept as a single sentence: the appliance
blames the dial setting, the owner's shower, and the optimistic
description of the result, then rejects a much grander job title.
Running this module validates the line and writes ``entry.txt`` to
``$MAKEFUN_OUTPUT_DIR`` when that variable is set, otherwise to
``/output`` (falling back to the current directory if ``/output``
is not writable), with exactly one trailing newline in that file.
"""

import os
from dataclasses import dataclass
from pathlib import Path


TEXT = (
    "I burned it because you set me to 6, left for a shower, "
    "and called it 'lightly toasted' - I am a toaster, "
    "not a smoke alarm with slots."
)
CHARACTER_CAP = 160
EXPECTED_LINES = 1
ANCHORS = (
    "set me to 6",
    "left for a shower",
    "lightly toasted",
    "smoke alarm with slots",
)


@dataclass(frozen=True)
class Audit:
    """Measurements taken from the candidate line."""

    characters: int
    lines: int
    anchors_present: bool
    trimmed: bool
    sentence_closed: bool

    @property
    def passed(self) -> bool:
        return (
            self.characters <= CHARACTER_CAP
            and self.lines == EXPECTED_LINES
            and self.anchors_present
            and self.trimmed
            and self.sentence_closed
        )


def audit(candidate: str) -> Audit:
    """Measure a candidate without changing it."""

    return Audit(
        characters=len(candidate),
        lines=candidate.count("\n") + 1 if candidate else 0,
        anchors_present=all(anchor in candidate for anchor in ANCHORS),
        trimmed=candidate == candidate.strip() and bool(candidate),
        sentence_closed=candidate.endswith("."),
    )


def gate(candidate: str) -> Audit:
    """Raise with a precise reason if the entry breaks a rule."""

    report = audit(candidate)
    problems: list[str] = []
    if report.characters > CHARACTER_CAP:
        problems.append(
            f"{report.characters} characters exceeds cap {CHARACTER_CAP}"
        )
    if report.lines != EXPECTED_LINES:
        problems.append(f"expected {EXPECTED_LINES} line, got {report.lines}")
    if not report.anchors_present:
        missing = [anchor for anchor in ANCHORS if anchor not in candidate]
        problems.append(f"missing anchor(s): {missing!r}")
    if not report.trimmed:
        problems.append("line is empty or has surrounding whitespace")
    if not report.sentence_closed:
        problems.append("line must end with a full stop")
    if problems:
        raise ValueError("; ".join(problems))
    return report


def render() -> str:
    """Return the validated entry text."""

    gate(TEXT)
    return TEXT


def main() -> None:
    report = gate(TEXT)
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    candidates = (
        [Path(env_dir)] if env_dir else [Path("/output"), Path.cwd()]
    )
    last_error: OSError | None = None
    for output_dir in candidates:
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / "entry.txt"
            output_path.write_text(TEXT + "\n", encoding="utf-8")
            break
        except OSError as exc:
            last_error = exc
    else:
        assert last_error is not None
        raise last_error
    print(TEXT)
    print(
        f"gate: {report.characters}/{CHARACTER_CAP} chars, "
        f"{report.lines} line(s), anchors ok"
    )


if __name__ == "__main__":
    main()
