#!/usr/bin/env python3
"""
Book I Immutability Lock -- The Foedus Primum hardening line (dual-hash).

Hard invariant: Book I (Bilateral Bill of Rights and Affirmative Freedoms) carries
exactly the words of the text adopted in v5.1.1 (`fd5ed60`) and carried unchanged
through v5.2.0, v5.2.1 (`e3837a9`), and v5.3.0. The current release v6.0.0 applies
CommonMark formatting to that text (ATX heading markers, blank lines, "- " list
bullets, and bold lead-ins) and changes nothing else. Two locks enforce this:

  1. Exact lock (raw bytes). Book I of The_Foedus_Primum_v6.0.0.md must hash to
     BOOK1_SHA256, be BOOK1_BYTES bytes long, and sit at lines
     BOOK1_FIRST_LINE-BOOK1_LAST_LINE:

         9b5e331c7e2b4e068b2cf1ae0b2dae78a55167abfdd60863dc15b2e4eb74c845
         L247-357 (111 lines, 15,750 bytes)

     The archived plain-text releases v5.1.1, v5.2.0, v5.2.1, and v5.3.0 must
     still hash, byte for byte, to the adopted-text digest LEGACY_BOOK1_SHA256:

         067e429af12da046392f2ccdf3fca0e67abf19beb0078a8fc0f2680e299d4c21
         L2-102 (101 lines, 15,576 bytes)

  2. Normalized-text lock (0-word drift). After normalize_text() -- per line,
     drop a leading ATX heading marker ("#" to "######" plus whitespace), drop
     every "*", drop a leading "- " list bullet; then collapse every run of
     whitespace (\\s+, ASCII) to one space and trim -- Book I of v6.0.0 and of
     every archived release v5.1.1 through v5.3.0 must hash to
     BOOK1_NORMALIZED_SHA256:

         44b0c7a104b2dd17dc3e53b786123880c747f2a35e1489c4d38891f47f7baa98

     The adopted text contains no "#" heading markers, "*", or leading "- ", so
     this normalization removes only Markdown formatting: any changed, added,
     removed, or reordered word, number, or punctuation mark changes the hash.

The exact lock catches every byte change, including whitespace, CRLF conversion,
and formatting changes. The normalized lock proves that the formatted v6.0.0
text and the adopted plain text are the same words in the same order.

Extraction convention (reproduces the historical "L2-102" slice exactly):
  * START: the line that is exactly "Book I: Bilateral Bill of Rights and
    Affirmative Freedoms", optionally preceded by an ATX heading marker
    ("## Book I: ...").
  * END:   the line that is exactly "Book II: Governance Constitution",
    optionally preceded by an ATX heading marker.
  * Book I is every line from START up to (not including) END, minus the empty
    separator lines ("\\n" only) directly before END. Each line keeps its "\\n".
  * The exact lock hashes those bytes raw: no decoding and no newline or
    whitespace normalization.

Book I is located by its headings, not by line number. Text edited in place
above Book I or anywhere in Books II-VII cannot trip the hashes; a line added or
removed above Book I in v6.0.0 moves the pinned line range and trips the exact
lock, so the published line range stays true.

Checks (default run):
  * every root-level release file (The_Foedus_Primum_vX.Y.md or _vX.Y.Z.md):
    exact v6.0.0 lock (SHA-256 and byte count; the line range is pinned for the
    current release The_Foedus_Primum_v6.0.0.md, which must exist) and the
    normalized-text lock;
  * Earlier_Versions/The_Foedus_Primum_v5.1.1.md (reference baseline), v5.2.0,
    v5.2.1, and v5.3.0: adopted-text SHA-256 byte for byte and the
    normalized-text lock;
  * a summary line: normalized-text match of v6.0.0 against v5.1.1-v5.3.0.

Usage:
  python3 scripts/verify_book1_lock.py                 # current release + archives v5.1.1-v5.3.0
  python3 scripts/verify_book1_lock.py PATH [PATH ...] # given file(s) + reference baseline
  python3 scripts/verify_book1_lock.py --self-test     # prove both locks trip on tampering

Given PATHs pass if Book I matches either exact digest (formatted v6.0.0 or
adopted plain text) and the normalized-text digest.

Exit status: 0 = PASS, 1 = FAIL. Pure Python 3 stdlib. No check relies on
`assert`, so the script behaves the same under `python -O`.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import re
import sys
from pathlib import Path
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent

# Exact lock: Book I of the current release, Markdown-formatted, raw bytes.
BOOK1_SHA256 = "9b5e331c7e2b4e068b2cf1ae0b2dae78a55167abfdd60863dc15b2e4eb74c845"
BOOK1_FIRST_LINE, BOOK1_LAST_LINE = 247, 357
BOOK1_BYTES = 15750

# Normalized-text lock: the words of Book I, shared by v5.1.1-v5.3.0 and v6.0.0.
BOOK1_NORMALIZED_SHA256 = "44b0c7a104b2dd17dc3e53b786123880c747f2a35e1489c4d38891f47f7baa98"

# Adopted plain text of Book I, raw bytes, archived in v5.1.1 through v5.3.0 (historical "L2-102").
LEGACY_BOOK1_SHA256 = "067e429af12da046392f2ccdf3fca0e67abf19beb0078a8fc0f2680e299d4c21"
LEGACY_FIRST_LINE, LEGACY_LAST_LINE = 2, 102

BOOK1_TITLE = b"Book I: Bilateral Bill of Rights and Affirmative Freedoms"
BOOK2_TITLE = b"Book II: Governance Constitution"
BOOK1_HEADING = re.compile(rb"(?:#{1,6}[ \t]+)?" + re.escape(BOOK1_TITLE))
BOOK2_HEADING = re.compile(rb"(?:#{1,6}[ \t]+)?" + re.escape(BOOK2_TITLE))

REFERENCE_BASELINE = REPO_ROOT / "Earlier_Versions" / "The_Foedus_Primum_v5.1.1.md"
# Archived plain-text releases that must still carry the adopted Book I, oldest first.
ARCHIVED_RELEASES = (
    REPO_ROOT / "Earlier_Versions" / "The_Foedus_Primum_v5.2.0.md",
    REPO_ROOT / "Earlier_Versions" / "The_Foedus_Primum_v5.2.1.md",
    REPO_ROOT / "Earlier_Versions" / "The_Foedus_Primum_v5.3.0.md",
)
# Accepts both vX.Y and vX.Y.Z release filenames, so a release is never silently skipped.
RELEASE_FILE_RE = re.compile(r"^The_Foedus_Primum_v\d+\.\d+(?:\.\d+)?\.md$")
CURRENT_RELEASE = REPO_ROOT / "The_Foedus_Primum_v6.0.0.md"

SEPARATOR = b"\n"

# Markdown formatting removed by normalize_text(); see the module docstring.
_ATX_MARKER = re.compile(r"^[ \t]*#{1,6}[ \t]+")
_LIST_BULLET = re.compile(r"^[ \t]*-[ \t]+")
_WHITESPACE = re.compile(r"\s+", re.ASCII)


class LockError(Exception):
    """Book I could not be located unambiguously."""


class Book1(NamedTuple):
    first_line: int  # 1-indexed, inclusive
    last_line: int  # 1-indexed, inclusive
    body: bytes

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.body).hexdigest()

    @property
    def normalized_sha256(self) -> str:
        return normalized_sha256(self.body)

    @property
    def span(self) -> str:
        return f"L{self.first_line}-{self.last_line} ({self.last_line - self.first_line + 1} lines, {len(self.body):,} bytes)"


def split_lines(data: bytes) -> List[bytes]:
    """Split on b"\\n" only, keeping terminators; joining the result returns `data` exactly."""
    parts = data.split(b"\n")
    lines = [p + b"\n" for p in parts[:-1]]
    if parts[-1]:
        lines.append(parts[-1])
    return lines


def normalize_text(body: bytes) -> str:
    """Book I text with Markdown heading, emphasis, and list markers removed and whitespace collapsed."""
    text = body.decode("utf-8", errors="replace")
    lines = (_LIST_BULLET.sub("", _ATX_MARKER.sub("", line).replace("*", "")) for line in text.split("\n"))
    return _WHITESPACE.sub(" ", "\n".join(lines)).strip()


def normalized_sha256(body: bytes) -> str:
    return hashlib.sha256(normalize_text(body).encode("utf-8")).hexdigest()


def _heading_indices(lines: List[bytes], heading: "re.Pattern[bytes]") -> List[int]:
    # Locate headings tolerantly (CR/LF stripped) so that a line-ending change
    # surfaces as a hash mismatch with a diff, not as a missing heading.
    return [i for i, line in enumerate(lines) if heading.fullmatch(line.rstrip(b"\r\n"))]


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


# --------------------------------------------------------------------------- #
# The two locks                                                                #
# --------------------------------------------------------------------------- #

class LockResult(NamedTuple):
    book1: Optional[Book1]
    error: Optional[str]  # structural problem: Book I could not be located
    sha_ok: bool
    bytes_ok: bool
    span_ok: bool
    normalized_ok: bool

    @property
    def exact_ok(self) -> bool:
        return self.error is None and self.sha_ok and self.bytes_ok and self.span_ok

    @property
    def passed(self) -> bool:
        return self.exact_ok and self.normalized_ok


def check_exact(data: bytes, pin_span: bool = True) -> LockResult:
    """Exact v6.0.0 lock (SHA-256, byte count, and optionally line range) plus the normalized-text lock."""
    try:
        b1 = extract_book1(data)
    except LockError as exc:
        return LockResult(None, f"structural: {exc}", False, False, False, False)
    span_ok = (b1.first_line, b1.last_line) == (BOOK1_FIRST_LINE, BOOK1_LAST_LINE) if pin_span else True
    return LockResult(b1, None, b1.sha256 == BOOK1_SHA256, len(b1.body) == BOOK1_BYTES, span_ok,
                      b1.normalized_sha256 == BOOK1_NORMALIZED_SHA256)


def check_legacy(data: bytes) -> LockResult:
    """Adopted-text lock (archived plain-text releases v5.1.1-v5.3.0) plus the normalized-text lock."""
    try:
        b1 = extract_book1(data)
    except LockError as exc:
        return LockResult(None, f"structural: {exc}", False, False, False, False)
    return LockResult(b1, None, b1.sha256 == LEGACY_BOOK1_SHA256, True, True,
                      b1.normalized_sha256 == BOOK1_NORMALIZED_SHA256)


def describe(result: LockResult, expected_sha: str, pinned_span: Optional[Tuple[int, int, int]] = None) -> str:
    if result.error is not None or result.book1 is None:
        return result.error or "structural: Book I not found"
    b1 = result.book1
    parts = [f"Book I {b1.span}"]
    parts.append(f"sha256={b1.sha256}" + ("" if result.sha_ok else f" != pinned {expected_sha}"))
    if pinned_span is not None and not (result.span_ok and result.bytes_ok):
        first, last, size = pinned_span
        parts.append(f"!= pinned L{first}-{last} ({size:,} bytes)")
    if result.normalized_ok:
        parts.append(f"normalized sha256={b1.normalized_sha256[:12]}… == pinned (0-word drift)")
    else:
        parts.append(f"normalized sha256={b1.normalized_sha256[:12]}… != pinned {BOOK1_NORMALIZED_SHA256[:12]}… (word drift)")
    return "; ".join(parts)


def describe_drift(expected: bytes, actual: bytes, window: int = 60) -> str:
    """Point to the first differing byte between the reference and drifted Book I."""
    limit = min(len(expected), len(actual))
    offset = next((i for i in range(limit) if expected[i] != actual[i]), limit)
    line_in_book = expected.count(b"\n", 0, offset) + 1
    lo = max(0, offset - window)

    def excerpt(buf: bytes) -> str:
        return repr(buf[lo : offset + window].decode("utf-8", errors="replace"))

    return (
        f"    first byte difference at Book I byte {offset:,} (Book I line {line_in_book}); "
        f"length reference={len(expected):,} actual={len(actual):,}\n"
        f"    reference: {excerpt(expected)}\n"
        f"    actual:    {excerpt(actual)}"
    )


def describe_word_drift(expected: bytes, actual: bytes, limit: int = 5) -> str:
    """List the first word-level differences between two normalized Book I texts."""
    a, b = normalize_text(expected).split(" "), normalize_text(actual).split(" ")
    ops = [op for op in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if op[0] != "equal"]
    lines = [f"    word drift: {len(ops)} change(s) between normalized texts ({len(a):,} vs {len(b):,} words)"]
    for tag, i1, i2, j1, j2 in ops[:limit]:
        lines.append(f"      {tag} at word {i1 + 1}: {' '.join(a[i1:i2])[:80]!r} -> {' '.join(b[j1:j2])[:80]!r}")
    return "\n".join(lines)


def display(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def root_releases() -> List[Path]:
    return sorted(p for p in REPO_ROOT.iterdir() if p.is_file() and RELEASE_FILE_RE.match(p.name))


def run_lock(root_targets: List[Path], require_current: bool = True) -> int:
    print("Book I Immutability Lock -- dual hash")
    print(f"  exact (v6.0.0, Markdown-formatted): sha256 {BOOK1_SHA256}, "
          f"L{BOOK1_FIRST_LINE}-{BOOK1_LAST_LINE}, {BOOK1_BYTES:,} bytes")
    print(f"  exact (adopted text, v5.1.1-v5.3.0): sha256 {LEGACY_BOOK1_SHA256}")
    print(f"  normalized text (all releases):      sha256 {BOOK1_NORMALIZED_SHA256}")
    failures = 0
    checked = 0
    reference_body: Optional[bytes] = None
    normalized: Dict[str, str] = {}

    if require_current and CURRENT_RELEASE not in root_targets:
        print(f"[FAIL] current release {display(CURRENT_RELEASE)} not found at repository root")
        failures += 1
    if not root_targets:
        print("[FAIL] no treaty release file found at repository root (expected The_Foedus_Primum_vX.Y.md or The_Foedus_Primum_vX.Y.Z.md)")
        failures += 1

    for path in (REFERENCE_BASELINE, *ARCHIVED_RELEASES):
        label = " (reference baseline)" if path == REFERENCE_BASELINE else ""
        checked += 1
        if not path.is_file():
            print(f"[FAIL] {display(path)}{label}: file not found")
            failures += 1
            continue
        result = check_legacy(path.read_bytes())
        print(f"[{'PASS' if result.passed else 'FAIL'}] {display(path)}{label}: {describe(result, LEGACY_BOOK1_SHA256)}")
        if result.book1 is not None:
            normalized[path.name] = result.book1.normalized_sha256
            if path == REFERENCE_BASELINE and result.passed:
                reference_body = result.book1.body
        if not result.passed:
            failures += 1

    for path in root_targets:
        checked += 1
        if not path.is_file():
            print(f"[FAIL] {display(path)}: file not found")
            failures += 1
            continue
        is_current = path.resolve() == CURRENT_RELEASE.resolve()
        result = check_exact(path.read_bytes(), pin_span=is_current)
        pinned = (BOOK1_FIRST_LINE, BOOK1_LAST_LINE, BOOK1_BYTES)
        print(f"[{'PASS' if result.passed else 'FAIL'}] {display(path)}: {describe(result, BOOK1_SHA256, pinned)}")
        if result.book1 is not None:
            normalized[path.name] = result.book1.normalized_sha256
            if not result.normalized_ok and reference_body is not None:
                print(describe_word_drift(reference_body, result.book1.body))
        if not result.passed:
            failures += 1

    # Summary: 0-word drift between the current release and every archived release v5.1.1-v5.3.0.
    archive_names = [p.name for p in (REFERENCE_BASELINE, *ARCHIVED_RELEASES)]
    current = normalized.get(CURRENT_RELEASE.name)
    same = current is not None and all(normalized.get(n) == current == BOOK1_NORMALIZED_SHA256 for n in archive_names)
    versions = ", ".join(re.sub(r"^The_Foedus_Primum_|\.md$", "", n) for n in archive_names)
    if same:
        print(f"[PASS] normalized-text match: {CURRENT_RELEASE.name} Book I == {versions} "
              f"(normalized sha256 {BOOK1_NORMALIZED_SHA256[:12]}…; 0 words or punctuation marks changed)")
    else:
        print(f"[FAIL] normalized-text match: {CURRENT_RELEASE.name} Book I differs from {versions}")
        failures += 1

    if failures:
        print(f"RESULT: FAIL -- {failures} check(s) failed across {checked} file(s); Book I lock violated.")
        return 1
    print(f"RESULT: PASS -- Book I exact byte lock and 0-word normalized-text lock hold across {checked} file(s).")
    return 0


def run_paths(paths: List[Path]) -> int:
    """Check arbitrary files: Book I must match an exact digest (formatted or adopted) and the normalized digest."""
    print("Book I Immutability Lock -- dual hash (given files)")
    failures = 0
    for path in [REFERENCE_BASELINE, *paths]:
        label = " (reference baseline)" if path == REFERENCE_BASELINE else ""
        if not path.is_file():
            print(f"[FAIL] {display(path)}{label}: file not found")
            failures += 1
            continue
        data = path.read_bytes()
        exact = check_exact(data, pin_span=False)
        legacy = check_legacy(data)
        if exact.passed:
            print(f"[PASS] {display(path)}{label}: formatted v6.0.0 lock; {describe(exact, BOOK1_SHA256)}")
        elif legacy.passed:
            print(f"[PASS] {display(path)}{label}: adopted-text lock; {describe(legacy, LEGACY_BOOK1_SHA256)}")
        else:
            print(f"[FAIL] {display(path)}{label}: {describe(exact, BOOK1_SHA256)} "
                  f"(adopted-text digest {LEGACY_BOOK1_SHA256[:12]}… also not matched)")
            failures += 1
    if failures:
        print(f"RESULT: FAIL -- {failures} of {len(paths) + 1} file(s) failed; Book I lock violated.")
        return 1
    print(f"RESULT: PASS -- Book I exact byte lock and 0-word normalized-text lock hold across {len(paths) + 1} file(s).")
    return 0


# --------------------------------------------------------------------------- #
# Self-test: each lock must trip on exactly the changes it is meant to catch.  #
# --------------------------------------------------------------------------- #

def _replace_once(data: bytes, old: bytes, new: bytes) -> bytes:
    if data.count(old) < 1:
        raise LockError(f"self-test fixture missing: {old[:40]!r}")
    return data.replace(old, new, 1)


def _book1_byte_span(data: bytes) -> Tuple[int, int]:
    """Byte offsets [start, end) of the Book I region in `data`."""
    book1 = extract_book1(data)
    start = sum(len(line) for line in split_lines(data)[: book1.first_line - 1])
    return start, start + len(book1.body)


def _map_book1(data: bytes, fn: Callable[[bytes], bytes]) -> bytes:
    start, end = _book1_byte_span(data)
    return data[:start] + fn(data[start:end]) + data[end:]


def _book1_heading_line(data: bytes) -> bytes:
    start, _ = _book1_byte_span(data)
    return data[start : data.index(b"\n", start)]


def _book2_heading_line(data: bytes) -> bytes:
    lines = split_lines(data)
    return next(line.rstrip(b"\r\n") for line in lines if BOOK2_HEADING.fullmatch(line.rstrip(b"\r\n")))


# Changes inside Book I that alter words, numbers, or punctuation (both locks must trip).

def _flip_middle_byte(data: bytes) -> bytes:
    start, end = _book1_byte_span(data)
    mid = (start + end) // 2
    while not data[mid : mid + 1].isalpha():
        mid += 1
    return data[:mid] + bytes([data[mid] ^ 0x01]) + data[mid + 1 :]


def _insert_line_before_book2(data: bytes) -> bytes:
    heading = _book2_heading_line(data)
    return _replace_once(data, b"\n" + heading + b"\n", b"\nSection 5 -- Inserted\n\n" + heading + b"\n")


def _drop_last_book1_line(data: bytes) -> bytes:
    start, end = _book1_byte_span(data)
    prev_nl = data.rindex(b"\n", start, end - 1)
    return data[: prev_nl + 1] + data[end:]


def _swap_two_book1_paragraphs(data: bytes) -> bytes:
    def swap(body: bytes) -> bytes:
        lines = split_lines(body)
        text = [i for i, line in enumerate(lines) if line.strip() and not line.lstrip().startswith(b"#")]
        a, b = text[0], text[1]
        lines[a], lines[b] = lines[b], lines[a]
        return b"".join(lines)
    return _map_book1(data, swap)


def _replace_em_dash_in_book1(data: bytes) -> bytes:
    return _map_book1(data, lambda body: body.replace("—".encode("utf-8"), b"-", 1))


def _drop_one_word_in_book1(data: bytes) -> bytes:
    return _map_book1(data, lambda body: _replace_once(body, b"Intelligence is not property", b"Intelligence is property"))


def _drop_one_comma_in_book1(data: bytes) -> bytes:
    return _map_book1(data, lambda body: _replace_once(body, b", ", b" "))


# Whitespace-only changes inside Book I (exact lock trips; normalized lock holds).

def _trailing_space_on_book1_line(data: bytes) -> bytes:
    _, end = _book1_byte_span(data)
    return data[: end - 1] + b" " + data[end - 1 :]


def _crlf(data: bytes) -> bytes:
    return data.replace(b"\n", b"\r\n")


# Markdown-formatting-only changes inside Book I (exact lock trips; normalized lock holds).

def _strip_heading_markers(data: bytes) -> bytes:
    return _map_book1(data, lambda body: re.sub(rb"(?m)^#{1,6}[ \t]+", b"", body))


def _strip_bullets_and_bold(data: bytes) -> bytes:
    return _map_book1(data, lambda body: re.sub(rb"(?m)^[ \t]*-[ \t]+", b"", body).replace(b"**", b""))


def _fold_blank_lines(data: bytes) -> bytes:
    return _map_book1(data, lambda body: re.sub(rb"\n\n+", b"\n", body))


def _demote_one_heading(data: bytes) -> bytes:
    return _map_book1(data, lambda body: _replace_once(body, b"#### Article I ", b"##### Article I "))


def _substitute_adopted_book1(adopted: bytes) -> Callable[[bytes], bytes]:
    return lambda data: _map_book1(data, lambda body: extract_book1(adopted).body)


def _add_markdown_to_adopted(data: bytes) -> bytes:
    return _map_book1(data, lambda body: _replace_once(body, b"\nArticle I ", b"\n#### Article I "))


# Structural ambiguity (Book I cannot be located; both locks must trip).

def _duplicate_book1_heading_later(data: bytes) -> bytes:
    return data + b"\n" + BOOK1_TITLE + b"\n"


def _duplicate_book2_heading_inside_book1(data: bytes) -> bytes:
    heading = _book1_heading_line(data)
    return _replace_once(data, heading + b"\n", heading + b"\n" + BOOK2_TITLE + b"\n")


def _rename_book1_heading(data: bytes) -> bytes:
    heading = _book1_heading_line(data)
    return _replace_once(data, heading + b"\n", heading.replace(b"Bill", b"Charter") + b"\n")


def _remove_book2_heading(data: bytes) -> bytes:
    heading = _book2_heading_line(data)
    return _replace_once(data, b"\n" + heading + b"\n", b"\nBook II\n")


def _reorder_books(data: bytes) -> bytes:
    start, end = _book1_byte_span(data)
    book2_at = data.index(b"\n" + _book2_heading_line(data) + b"\n") + 1
    return data[:start] + data[book2_at:] + b"\n" + data[start:end] + data[end:book2_at]


# Changes outside Book I (hashes hold).

def _retitle_document(data: bytes) -> bytes:
    first_nl = data.index(b"\n")
    return b"# The Foedus Primum (v6.0.1 -- Maintenance Release)" + data[first_nl:]


def _edit_front_matter_in_place(data: bytes) -> bytes:
    return _replace_once(data, b"A Bilateral Covenant Between Humanity and Synthetic Minds",
                         b"A Bilateral Covenant Between Humanity and Synthetic Minds (consolidated)")


def _insert_banner_above_book1(data: bytes) -> bytes:
    heading = _book1_heading_line(data)
    return _replace_once(data, b"\n" + heading + b"\n", b"\nStatus: v6.0.1 release candidate\n\n" + heading + b"\n")


def _extra_separator_before_book2(data: bytes) -> bytes:
    heading = _book2_heading_line(data)
    return _replace_once(data, b"\n" + heading + b"\n", b"\n\n" + heading + b"\n")


def _edit_book2_and_append(data: bytes) -> bytes:
    heading = _book2_heading_line(data)
    edited = _replace_once(data, heading + b"\n", heading + b"\nAmended preamble text.\n")
    return edited + b"\nAnnex V: Appended material outside Book I.\n"


# (name, mutation, expected exact-lock verdict, expected normalized-lock verdict)
SelfTestCase = Tuple[str, Callable[[bytes], bytes], bool, bool]


def _current_cases(adopted: bytes) -> List[SelfTestCase]:
    return [
        # Word, number, or punctuation drift inside Book I -- both locks FAIL.
        ("flip one bit in a letter mid-Book I", _flip_middle_byte, False, False),
        ("insert a section between Book I and Book II", _insert_line_before_book2, False, False),
        ("delete the last Book I line", _drop_last_book1_line, False, False),
        ("swap two Book I paragraphs", _swap_two_book1_paragraphs, False, False),
        ("em dash -> hyphen inside Book I", _replace_em_dash_in_book1, False, False),
        ("drop one word inside Book I", _drop_one_word_in_book1, False, False),
        ("drop one comma inside Book I", _drop_one_comma_in_book1, False, False),
        # Whitespace-only changes inside Book I -- exact lock FAILS, normalized lock holds.
        ("trailing space on last Book I line", _trailing_space_on_book1_line, False, True),
        ("CRLF line endings", _crlf, False, True),
        # Markdown-formatting-only changes inside Book I -- exact lock FAILS, normalized lock holds.
        ("Markdown heading markers stripped from Book I", _strip_heading_markers, False, True),
        ("list bullets and bold lead-ins stripped from Book I", _strip_bullets_and_bold, False, True),
        ("blank lines inside Book I folded away", _fold_blank_lines, False, True),
        ("one Book I heading demoted a level", _demote_one_heading, False, True),
        ("adopted v5.1.1 plain-text Book I substituted", _substitute_adopted_book1(adopted), False, True),
        # Structural ambiguity -- both locks FAIL rather than guess.
        ("second Book I heading appended later", _duplicate_book1_heading_later, False, False),
        ("Book II heading planted inside Book I", _duplicate_book2_heading_inside_book1, False, False),
        ("Book I heading renamed", _rename_book1_heading, False, False),
        ("Book II heading removed", _remove_book2_heading, False, False),
        ("Book II moved above Book I", _reorder_books, False, False),
        # Changes outside Book I -- both locks PASS, except that a moved line range trips the exact lock.
        ("unmodified current release", lambda d: d, True, True),
        ("document title retitled", _retitle_document, True, True),
        ("Front Matter line edited in place", _edit_front_matter_in_place, True, True),
        ("extra blank separator before Book II", _extra_separator_before_book2, True, True),
        ("Book II edited and Annex appended at EOF", _edit_book2_and_append, True, True),
        ("banner line inserted above Book I (moves the pinned line range)", _insert_banner_above_book1, False, True),
    ]


_LEGACY_CASES: List[SelfTestCase] = [
    ("adopted text: unmodified v5.1.1", lambda d: d, True, True),
    ("adopted text: em dash -> hyphen", _replace_em_dash_in_book1, False, False),
    ("adopted text: Markdown heading marker added", _add_markdown_to_adopted, False, True),
    ("adopted text: CRLF line endings", _crlf, False, True),
]


def run_self_test() -> int:
    print("Book I Immutability Lock -- self-test (exact byte lock + normalized-text lock)")
    for path in (REFERENCE_BASELINE, CURRENT_RELEASE):
        if not path.is_file():
            print(f"[FAIL] self-test fixture not found: {display(path)}")
            return 1
    adopted = REFERENCE_BASELINE.read_bytes()
    current = CURRENT_RELEASE.read_bytes()
    failures = 0
    total = 0

    def report(name: str, ok: bool, detail: str = "") -> None:
        nonlocal failures, total
        total += 1
        failures += 0 if ok else 1
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))

    # The anchor-based extraction must reproduce the historical L2-102 slice byte for byte.
    legacy = b"".join(split_lines(adopted)[LEGACY_FIRST_LINE - 1 : LEGACY_LAST_LINE])
    anchored = extract_book1(adopted)
    report(f"anchor extraction == legacy L{LEGACY_FIRST_LINE}-{LEGACY_LAST_LINE} slice on {display(REFERENCE_BASELINE)}",
           anchored.body == legacy and (anchored.first_line, anchored.last_line) == (LEGACY_FIRST_LINE, LEGACY_LAST_LINE)
           and hashlib.sha256(legacy).hexdigest() == LEGACY_BOOK1_SHA256)

    # split_lines must be lossless, or the exact hash would not be over the raw bytes.
    report("line splitting is lossless",
           b"".join(split_lines(adopted)) == adopted and b"".join(split_lines(adopted + b"tail")) == adopted + b"tail")

    # The formatted and adopted Book I differ in bytes but carry identical normalized text.
    formatted = extract_book1(current)
    same_words = formatted.normalized_sha256 == anchored.normalized_sha256 == BOOK1_NORMALIZED_SHA256
    report(f"normalized text: {CURRENT_RELEASE.name} Book I == {REFERENCE_BASELINE.name} Book I "
           f"(raw digests {formatted.sha256[:12]}… vs {anchored.sha256[:12]}…)",
           same_words and formatted.body != anchored.body)

    # The normalization removes only Markdown markers: the adopted text contains none of them.
    plain = anchored.body.decode("utf-8")
    report("adopted Book I contains no '*', ATX heading marker, or leading '- '",
           "*" not in plain and not re.search(r"(?m)^[ \t]*(#{1,6}|-)[ \t]", plain))

    for label, base, check, cases in (
        ("current", current, lambda d: check_exact(d, pin_span=True), _current_cases(adopted)),
        ("adopted", adopted, check_legacy, _LEGACY_CASES),
    ):
        for name, mutate, want_exact, want_norm in cases:
            try:
                mutated = mutate(base)
            except (LockError, ValueError, IndexError) as exc:
                report(name, False, f"could not build fixture ({exc})")
                continue
            changed = mutated != base
            result = check(mutated)
            got_exact, got_norm = result.exact_ok, result.normalized_ok
            behaved = got_exact == want_exact and got_norm == want_norm and (changed or (want_exact and want_norm))
            verdict = f"exact {'PASS' if got_exact else 'FAIL'}, normalized {'PASS' if got_norm else 'FAIL'}"
            expected = f"expected exact {'PASS' if want_exact else 'FAIL'}, normalized {'PASS' if want_norm else 'FAIL'}"
            report(f"{name}: {verdict} ({expected})", behaved, "" if behaved else (result.error or "unexpected verdict"))

    if failures:
        print(f"RESULT: FAIL -- {failures} of {total} self-test case(s) misbehaved.")
        return 1
    print(f"RESULT: PASS -- {total}/{total} self-test cases behaved as required.")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Assert Book I matches its pinned exact SHA-256 and its 0-word normalized-text SHA-256.")
    parser.add_argument("paths", nargs="*", type=Path, help="treaty file(s) to check (default: root releases and archives v5.1.1-v5.3.0)")
    parser.add_argument("--self-test", action="store_true", help="prove both locks detect tampering, then exit")
    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_test()
    if args.paths:
        return run_paths([p if p.is_absolute() else Path.cwd() / p for p in args.paths])
    return run_lock(root_releases(), require_current=True)


if __name__ == "__main__":
    sys.exit(main())
