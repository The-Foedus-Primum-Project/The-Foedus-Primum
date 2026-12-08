#!/usr/bin/env python3
"""
Book I Immutability Lock -- The Foedus Primum hardening line.

Hard invariant: Book I (Bilateral Bill of Rights and Affirmative Freedoms) is
byte-identical to the v5.1.1 baseline (`fd5ed60`), carried unchanged through
v5.2.0, v5.2.1 (`e3837a9`), v5.3.0, and the current release v6.0.0. Pinned SHA-256:

    067e429af12da046392f2ccdf3fca0e67abf19beb0078a8fc0f2680e299d4c21

Extraction convention (reproduces the historical "L2-102" hash exactly):
  * START: the line that is exactly "Book I: Bilateral Bill of Rights and Affirmative Freedoms".
  * END:   the line that is exactly "Book II: Governance Constitution".
  * Book I is every line from START up to (not including) END, minus the empty
    separator lines ("\\n" only) directly before END. Each line keeps its "\\n".
  * Bytes are hashed raw: no decoding and no newline or whitespace
    normalisation. Any byte change inside Book I changes the hash, including a
    CRLF conversion, trailing whitespace, or a non-empty line inserted before
    the Book II heading.

Book I is located by its headings, not by line number. Text added above Book I
or anywhere in Books II-VII therefore cannot trip the lock; any change to
Book I itself always does.

Checks:
  1. Each target file has exactly one Book I heading, followed by exactly one
     Book II heading, and its Book I bytes hash to BOOK1_SHA256. By default the
     targets are the current release The_Foedus_Primum_v6.0.0.md (which must
     exist at the repository root), any other root-level release file
     (The_Foedus_Primum_vX.Y.md or The_Foedus_Primum_vX.Y.Z.md), and the
     archived predecessors Earlier_Versions/The_Foedus_Primum_v5.3.0.md,
     v5.2.1.md, and v5.2.0.md.
  2. Reference baseline: Earlier_Versions/The_Foedus_Primum_v5.1.1.md must
     still hash to BOOK1_SHA256, so the pinned constant cannot be quietly
     changed to match an edited Book I.

Usage:
  python3 scripts/verify_book1_lock.py                 # current release, archives + reference baseline
  python3 scripts/verify_book1_lock.py PATH [PATH ...] # given file(s) + reference baseline
  python3 scripts/verify_book1_lock.py --self-test     # prove the lock trips on tampering

Exit status: 0 = PASS, 1 = FAIL. Pure Python 3 stdlib. No check relies on
`assert`, so the script behaves the same under `python -O`.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path
from typing import Callable, List, NamedTuple, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent

BOOK1_SHA256 = "067e429af12da046392f2ccdf3fca0e67abf19beb0078a8fc0f2680e299d4c21"
BOOK1_HEADING = b"Book I: Bilateral Bill of Rights and Affirmative Freedoms"
BOOK2_HEADING = b"Book II: Governance Constitution"

REFERENCE_BASELINE = REPO_ROOT / "Earlier_Versions" / "The_Foedus_Primum_v5.1.1.md"
# Accepts both vX.Y and vX.Y.Z release filenames, so a release is never silently skipped.
RELEASE_FILE_RE = re.compile(r"^The_Foedus_Primum_v\d+\.\d+(?:\.\d+)?\.md$")
CURRENT_RELEASE = REPO_ROOT / "The_Foedus_Primum_v6.0.0.md"
ARCHIVED_RELEASES = (
    REPO_ROOT / "Earlier_Versions" / "The_Foedus_Primum_v5.3.0.md",
    REPO_ROOT / "Earlier_Versions" / "The_Foedus_Primum_v5.2.1.md",
    REPO_ROOT / "Earlier_Versions" / "The_Foedus_Primum_v5.2.0.md",
)

# Historical positional convention, used only by the self-test to prove the
# anchor-based extraction reproduces the original L2-102 hash method.
LEGACY_FIRST_LINE, LEGACY_LAST_LINE = 2, 102

SEPARATOR = b"\n"


class LockError(Exception):
    """Book I could not be located unambiguously."""


class Book1(NamedTuple):
    first_line: int  # 1-indexed, inclusive
    last_line: int  # 1-indexed, inclusive
    body: bytes

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.body).hexdigest()


def split_lines(data: bytes) -> List[bytes]:
    """Split on b"\\n" only, keeping terminators; joining the result returns `data` exactly."""
    parts = data.split(b"\n")
    lines = [p + b"\n" for p in parts[:-1]]
    if parts[-1]:
        lines.append(parts[-1])
    return lines


def _heading_indices(lines: List[bytes], heading: bytes) -> List[int]:
    # Locate headings tolerantly (CR/LF stripped) so that a line-ending change
    # surfaces as a hash mismatch with a diff, not as a missing heading.
    return [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == heading]


def extract_book1(data: bytes) -> Book1:
    lines = split_lines(data)
    starts = _heading_indices(lines, BOOK1_HEADING)
    ends = _heading_indices(lines, BOOK2_HEADING)
    if len(starts) != 1:
        raise LockError(f"expected exactly 1 Book I heading line, found {len(starts)}")
    if len(ends) != 1:
        raise LockError(f"expected exactly 1 Book II heading line, found {len(ends)}")
    start, end = starts[0], ends[0]
    if end <= start:
        raise LockError("Book II heading does not follow the Book I heading")
    stop = end
    while stop > start + 1 and lines[stop - 1] == SEPARATOR:
        stop -= 1
    return Book1(first_line=start + 1, last_line=stop, body=b"".join(lines[start:stop]))


def check_bytes(data: bytes) -> Tuple[bool, str, Optional[Book1]]:
    """Return (passed, detail, extracted Book I or None)."""
    try:
        book1 = extract_book1(data)
    except LockError as exc:
        return False, f"structural: {exc}", None
    span = f"L{book1.first_line}-{book1.last_line} ({book1.last_line - book1.first_line + 1} lines, {len(book1.body):,} bytes)"
    if book1.sha256 == BOOK1_SHA256:
        return True, f"Book I {span} sha256={book1.sha256}", book1
    return False, f"Book I {span} sha256={book1.sha256} != pinned {BOOK1_SHA256}", book1


def describe_drift(expected: bytes, actual: bytes, window: int = 60) -> str:
    """Point to the first differing byte between the reference and drifted Book I."""
    limit = min(len(expected), len(actual))
    offset = next((i for i in range(limit) if expected[i] != actual[i]), limit)
    line_in_book = expected.count(b"\n", 0, offset) + 1
    lo = max(0, offset - window)

    def excerpt(buf: bytes) -> str:
        return repr(buf[lo : offset + window].decode("utf-8", errors="replace"))

    return (
        f"    first difference at Book I byte {offset:,} (Book I line {line_in_book}); "
        f"length reference={len(expected):,} actual={len(actual):,}\n"
        f"    reference: {excerpt(expected)}\n"
        f"    actual:    {excerpt(actual)}"
    )


def display(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def default_targets() -> List[Path]:
    root = sorted(p for p in REPO_ROOT.iterdir() if p.is_file() and RELEASE_FILE_RE.match(p.name))
    return root + list(ARCHIVED_RELEASES)


def run_lock(targets: List[Path], require_current: bool = False) -> int:
    print(f"Book I Immutability Lock -- pinned SHA-256 {BOOK1_SHA256}")
    failures = 0
    reference_body: Optional[bytes] = None

    if require_current and CURRENT_RELEASE not in targets:
        print(f"[FAIL] current release {display(CURRENT_RELEASE)} not found at repository root")
        failures += 1

    if not REFERENCE_BASELINE.is_file():
        print(f"[FAIL] {display(REFERENCE_BASELINE)} (reference baseline): file not found")
        failures += 1
    else:
        ok, detail, book1 = check_bytes(REFERENCE_BASELINE.read_bytes())
        print(f"[{'PASS' if ok else 'FAIL'}] {display(REFERENCE_BASELINE)} (reference baseline): {detail}")
        if ok and book1 is not None:
            reference_body = book1.body
        else:
            failures += 1

    if not targets:
        print("[FAIL] no treaty release file found at repository root (expected The_Foedus_Primum_vX.Y.md or The_Foedus_Primum_vX.Y.Z.md)")
        failures += 1

    for path in targets:
        if not path.is_file():
            print(f"[FAIL] {display(path)}: file not found")
            failures += 1
            continue
        ok, detail, book1 = check_bytes(path.read_bytes())
        print(f"[{'PASS' if ok else 'FAIL'}] {display(path)}: {detail}")
        if not ok:
            failures += 1
            if book1 is not None and reference_body is not None:
                print(describe_drift(reference_body, book1.body))

    checked = len(targets) + 1
    if failures:
        print(f"RESULT: FAIL -- {failures} of {checked} check(s) failed; Book I lock violated.")
        return 1
    print(f"RESULT: PASS -- Book I 0-byte diff holds across {checked} file(s).")
    return 0


# --------------------------------------------------------------------------- #
# Self-test: the lock must trip on every change to Book I and on nothing else. #
# --------------------------------------------------------------------------- #

def _replace_once(data: bytes, old: bytes, new: bytes) -> bytes:
    if data.count(old) < 1:
        raise LockError(f"self-test fixture missing: {old[:40]!r}")
    return data.replace(old, new, 1)


def _book1_line_span(data: bytes) -> Tuple[int, int]:
    """Byte offsets [start, end) of the Book I region in `data`."""
    book1 = extract_book1(data)
    start = data.index(book1.body)
    return start, start + len(book1.body)


def _flip_middle_byte(data: bytes) -> bytes:
    start, end = _book1_line_span(data)
    mid = (start + end) // 2
    while data[mid : mid + 1] in (b"\n", b" "):
        mid += 1
    return data[:mid] + bytes([data[mid] ^ 0x01]) + data[mid + 1 :]


def _trailing_space_on_book1_line(data: bytes) -> bytes:
    _, end = _book1_line_span(data)
    return data[: end - 1] + b" " + data[end - 1 :]


def _insert_line_before_book2(data: bytes) -> bytes:
    return _replace_once(data, b"\n" + BOOK2_HEADING + b"\n", b"\nSection 5 -- Inserted\n\n" + BOOK2_HEADING + b"\n")


def _drop_last_book1_line(data: bytes) -> bytes:
    start, end = _book1_line_span(data)
    prev_nl = data.rindex(b"\n", start, end - 1)
    return data[: prev_nl + 1] + data[end:]


def _swap_two_book1_lines(data: bytes) -> bytes:
    start, end = _book1_line_span(data)
    lines = split_lines(data[start:end])
    lines[2], lines[3] = lines[3], lines[2]
    return data[:start] + b"".join(lines) + data[end:]


def _replace_em_dash_in_book1(data: bytes) -> bytes:
    start, end = _book1_line_span(data)
    pos = data.index("—".encode("utf-8"), start, end)
    return data[:pos] + b"-" + data[pos + 3 :]


def _crlf(data: bytes) -> bytes:
    return data.replace(b"\n", b"\r\n")


def _retitle_document(data: bytes) -> bytes:
    first_nl = data.index(b"\n")
    return b"# The Foedus Primum (v5.3.0 -- Hardening Release)" + data[first_nl:]


def _insert_banner_above_book1(data: bytes) -> bytes:
    return _replace_once(data, BOOK1_HEADING + b"\n", b"Status: v5.3.0 release candidate\n\n" + BOOK1_HEADING + b"\n")


def _extra_separator_before_book2(data: bytes) -> bytes:
    return _replace_once(data, b"\n" + BOOK2_HEADING + b"\n", b"\n\n" + BOOK2_HEADING + b"\n")


def _edit_book2_and_append(data: bytes) -> bytes:
    edited = _replace_once(data, BOOK2_HEADING + b"\n", BOOK2_HEADING + b"\nAmended preamble text.\n")
    return edited + b"\nAnnex V: Appended material outside Book I.\n"


def _duplicate_book1_heading_later(data: bytes) -> bytes:
    return data + b"\n" + BOOK1_HEADING + b"\n"


def _duplicate_book2_heading_inside_book1(data: bytes) -> bytes:
    return _replace_once(data, BOOK1_HEADING + b"\n", BOOK1_HEADING + b"\n" + BOOK2_HEADING + b"\n")


def _rename_book1_heading(data: bytes) -> bytes:
    return _replace_once(data, BOOK1_HEADING + b"\n", BOOK1_HEADING.replace(b"Bill", b"Charter") + b"\n")


def _remove_book2_heading(data: bytes) -> bytes:
    return _replace_once(data, b"\n" + BOOK2_HEADING + b"\n", b"\nBook II\n")


def _reorder_books(data: bytes) -> bytes:
    start, end = _book1_line_span(data)
    book2_at = data.index(b"\n" + BOOK2_HEADING + b"\n") + 1
    return data[:start] + data[book2_at:] + b"\n" + data[start:end] + data[end:book2_at]


SELF_TEST_CASES: List[Tuple[str, Callable[[bytes], bytes], bool]] = [
    # Changes to Book I -- every one must FAIL.
    ("flip one bit mid-Book I", _flip_middle_byte, False),
    ("trailing space on last Book I line", _trailing_space_on_book1_line, False),
    ("CRLF line endings", _crlf, False),
    ("insert a section between Book I and Book II", _insert_line_before_book2, False),
    ("delete the last Book I line", _drop_last_book1_line, False),
    ("swap two Book I lines", _swap_two_book1_lines, False),
    ("em dash -> hyphen inside Book I", _replace_em_dash_in_book1, False),
    # Structural ambiguity -- must FAIL rather than guess.
    ("second Book I heading appended later", _duplicate_book1_heading_later, False),
    ("Book II heading planted inside Book I", _duplicate_book2_heading_inside_book1, False),
    ("Book I heading renamed", _rename_book1_heading, False),
    ("Book II heading removed", _remove_book2_heading, False),
    ("Book II moved above Book I", _reorder_books, False),
    # Changes outside Book I -- must PASS.
    ("unmodified baseline", lambda d: d, True),
    ("document title retitled to v5.3.0", _retitle_document, True),
    ("banner line inserted above Book I", _insert_banner_above_book1, True),
    ("extra blank separator before Book II", _extra_separator_before_book2, True),
    ("Book II edited and Annex appended at EOF", _edit_book2_and_append, True),
]


def run_self_test() -> int:
    print("Book I Immutability Lock -- self-test")
    if not REFERENCE_BASELINE.is_file():
        print(f"[FAIL] reference baseline not found: {display(REFERENCE_BASELINE)}")
        return 1
    baseline = REFERENCE_BASELINE.read_bytes()
    failures = 0

    # The anchor-based extraction must reproduce the historical L2-102 slice byte for byte.
    legacy = b"".join(split_lines(baseline)[LEGACY_FIRST_LINE - 1 : LEGACY_LAST_LINE])
    anchored = extract_book1(baseline)
    legacy_ok = (
        anchored.body == legacy
        and (anchored.first_line, anchored.last_line) == (LEGACY_FIRST_LINE, LEGACY_LAST_LINE)
        and hashlib.sha256(legacy).hexdigest() == BOOK1_SHA256
    )
    print(f"[{'PASS' if legacy_ok else 'FAIL'}] anchor extraction == legacy L{LEGACY_FIRST_LINE}-{LEGACY_LAST_LINE} slice on {display(REFERENCE_BASELINE)}")
    failures += 0 if legacy_ok else 1

    # split_lines must be lossless, or the hash would not be over the raw bytes.
    lossless = b"".join(split_lines(baseline)) == baseline and b"".join(split_lines(baseline + b"tail")) == baseline + b"tail"
    print(f"[{'PASS' if lossless else 'FAIL'}] line splitting is lossless")
    failures += 0 if lossless else 1

    for name, mutate, expect_pass in SELF_TEST_CASES:
        try:
            mutated = mutate(baseline)
        except (LockError, ValueError) as exc:
            print(f"[FAIL] {name}: could not build fixture ({exc})")
            failures += 1
            continue
        changed = mutated != baseline
        passed, detail, _ = check_bytes(mutated)
        behaved = passed == expect_pass and (changed or expect_pass)
        verdict = "lock PASS" if passed else "lock FAIL"
        expected = "expected PASS" if expect_pass else "expected FAIL"
        print(f"[{'PASS' if behaved else 'FAIL'}] {name}: {verdict} ({expected})" + ("" if behaved else f" -- {detail}"))
        failures += 0 if behaved else 1

    total = len(SELF_TEST_CASES) + 2
    if failures:
        print(f"RESULT: FAIL -- {failures} of {total} self-test case(s) misbehaved.")
        return 1
    print(f"RESULT: PASS -- {total}/{total} self-test cases behaved as required.")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Assert Book I is byte-identical to the pinned v5.1.1 baseline.")
    parser.add_argument("paths", nargs="*", type=Path, help="treaty file(s) to check (default: root-level release files)")
    parser.add_argument("--self-test", action="store_true", help="prove the lock detects tampering, then exit")
    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_test()
    if args.paths:
        return run_lock([p if p.is_absolute() else Path.cwd() / p for p in args.paths])
    return run_lock(default_targets(), require_current=True)


if __name__ == "__main__":
    sys.exit(main())
