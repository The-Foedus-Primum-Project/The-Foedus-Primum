#!/usr/bin/env python3
"""Book I outward-reference and anchor lock for the unified v6.0 master treaty.

Freezing Book I's bytes is not enough if the anchors Book I points at move or vanish.
This check proves, for a compiled treaty (default: The_Foedus_Primum_v6.0.0.md), that:

  1. Book I passes the dual lock of scripts/verify_book1_lock.py: the target's
     Markdown-formatted Book I matches the pinned exact SHA-256 and byte count, the
     baseline's plain-text Book I matches the adopted-text SHA-256, and both carry the
     same normalized text (0-word drift; reusing that script's extraction and
     normalization).
  2. Every Book, Part, Article, Section, Schedule, and Annex anchor cited inside Book I
     resolves in the compiled treaty.
  3. Every institution or machinery anchor that Book I relies on by name still exists
     at a stable heading (impartial adjudication, recognition machinery, subordinate
     compacts, accreditation, economic transition).
  4. Every structural heading anchor of the frozen baseline (v5.3.0, archived in
     Earlier_Versions/) still exists in the
     compiled treaty, live or as a [Reserved] stub, so no outward citation can dangle.
  5. Every [Reserved — consolidated into ...] stub names a successor that resolves.
  6. The Book I non-application statements exist in Book II's Interpretive Bridge and in
     the Front Matter Glossary.

Heading lines are compared after removing leading CommonMark markup (an ATX heading
marker, a list bullet, or a bold opener; check_cross_refs.heading_text), so the
Markdown-formatted v6.0.0 text and the plain v5.3.0 baseline are read alike.

Prints one [PASS]/[FAIL] line per check and ends with "RESULT: PASS" or "RESULT: FAIL";
the exit status is non-zero on any failure.

Usage:
  python3 scripts/verify_book1_refs.py [PATH] [--baseline PATH]
  python3 scripts/verify_book1_refs.py --self-test
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import List, Tuple

SCRIPTS = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

import check_cross_refs as ccr  # noqa: E402
import verify_book1_lock as lock  # noqa: E402

DEFAULT_TARGET = REPO_ROOT / "The_Foedus_Primum_v6.0.0.md"
DEFAULT_BASELINE = REPO_ROOT / "Earlier_Versions" / "The_Foedus_Primum_v5.3.0.md"

ROMAN = ccr.ROMAN
HEADING_RES = (
    ccr.H_BOOK, ccr.H_ANNEX, ccr.H_PROTOCOL, ccr.H_TITLE, ccr.H_ARTICLE_ROMAN, ccr.H_ARTICLE_ARABIC,
    ccr.H_PART, ccr.H_SECTION, ccr.H_SCHEDULE, ccr.H_DECLARATION, ccr.H_RUNG,
)

# Institutions and machinery that Book I relies on by phrase rather than by citation.
# Each phrase must occur in Book I (keeping this table honest), and each target must be a
# heading line that exists in the compiled treaty (exact line, or prefix ending in " — ").
INSTITUTION_ANCHORS: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("Non-Aggression Boundary", ("Section 2 — The Non-Aggression Boundary and Bounded Emergency Derogation",)),
    ("Irreversibility Priority", ("Shared Physical Principle — Irreversibility Priority",)),
    ("impartial adjudication", ("Article V — The Bilateral Judiciary", "Section 3 — The Anti-Vigilantism Rule")),
    ("impartial determination", ("Section 3 — The Permanent Bilateral Recognition Panel", "Book IV: Accreditation Standard")),
    ("recognition machinery", ("Article I — Recognition, Standing, and the Spectrum of Sentience", "Book IV: Accreditation Standard")),
    ("subordinate, amendable compacts", ("Article VII — Subordinate Compacts and Amendments", "Section 1 — Subordinate Compacts", "Section 3 — The Unamendable Core")),
    ("accreditation procedures", ("Book IV: Accreditation Standard",)),
    ("economic transition mechanisms", ("Book III: Economic Transition Compact",)),
)

BRIDGE_STATEMENT = "It does not modify, define, or apply to any term of Book I"
GLOSSARY_STATEMENT = "No entry in this Concordance and Glossary modifies, defines, or applies to any term of Book I"
MEANING_STATEMENT = '"biological human"'
RESERVED_RE = re.compile(r"^\[Reserved — consolidated into (?P<target>.+?)\.\]$")

REF_BOOK = re.compile(rf"\bBook ({ROMAN})(?![A-Za-z0-9])")
REF_ARTICLE = re.compile(rf"\bArticles? ({ROMAN})(?![A-Za-z0-9])")
REF_PART = re.compile(rf"\bParts? ({ROMAN})(?![A-Za-z0-9])")
REF_SECTION = re.compile(r"\bSections? (\d+)(?![0-9])")


def is_heading(line: str) -> bool:
    text = ccr.heading_text(line)
    return any(rx.match(text) for rx in HEADING_RES)


def book1_span(text: str) -> Tuple[int, int]:
    """0-indexed [start, stop) line span of Book I in `text`, via the lock's own extractor."""
    b1 = lock.extract_book1(text.encode("utf-8"))
    return b1.first_line - 1, b1.last_line


def check(target_text: str, baseline_text: str) -> List[Tuple[bool, str]]:
    results: List[Tuple[bool, str]] = []
    lines = target_text.split("\n")
    idx = ccr.build_index(lines)

    # 1. Dual lock: exact bytes on the target, adopted text on the baseline, same normalized text --
    try:
        t_b1 = lock.extract_book1(target_text.encode("utf-8"))
        b_b1 = lock.extract_book1(baseline_text.encode("utf-8"))
    except lock.LockError as exc:
        return [(False, f"Book I dual lock: {exc}")]
    exact_ok = t_b1.sha256 == lock.BOOK1_SHA256 and len(t_b1.body) == lock.BOOK1_BYTES
    base_ok = b_b1.sha256 == lock.LEGACY_BOOK1_SHA256
    words_ok = t_b1.normalized_sha256 == b_b1.normalized_sha256 == lock.BOOK1_NORMALIZED_SHA256
    results.append((exact_ok and base_ok and words_ok,
                    f"Book I dual lock: target L{t_b1.first_line}-{t_b1.last_line} ({len(t_b1.body):,} bytes) "
                    f"sha256={t_b1.sha256[:12]}… {'==' if exact_ok else '!='} pinned {lock.BOOK1_SHA256[:12]}…; "
                    f"baseline sha256={b_b1.sha256[:12]}… {'==' if base_ok else '!='} adopted {lock.LEGACY_BOOK1_SHA256[:12]}…; "
                    f"normalized text {'==' if words_ok else '!='} baseline ({t_b1.normalized_sha256[:12]}…, "
                    f"{'0-word drift' if words_ok else 'word drift'})"))

    start, stop = book1_span(target_text)
    b1_lines = lines[start:stop]
    b1_text = "\n".join(b1_lines)

    # 2. Explicit anchors cited inside Book I ------------------------------------
    cited, missing = 0, []
    part_sections = {p for p in idx.units if len(p) == 3 and p[0] == "Book I" and p[2].startswith("Section ")}
    for off, line in enumerate(b1_lines):
        if is_heading(line):
            continue
        n = start + off + 1
        for m in REF_BOOK.finditer(line):
            cited += 1
            if not idx.exists((f"Book {m.group(1)}",)):
                missing.append(f"L{n}: Book {m.group(1)}")
        for m in REF_ARTICLE.finditer(line):
            cited += 1
            if not idx.exists(("Book I", f"Article {m.group(1)}")):
                missing.append(f"L{n}: Book I, Article {m.group(1)}")
        for m in REF_PART.finditer(line):
            cited += 1
            if not idx.exists(("Book I", f"Part {m.group(1)}")):
                missing.append(f"L{n}: Book I, Part {m.group(1)}")
        for m in REF_SECTION.finditer(line):
            cited += 1
            if not any(p[2] == f"Section {m.group(1)}" for p in part_sections):
                missing.append(f"L{n}: Book I, Section {m.group(1)}")
    # Chained citations (e.g. "Book IV, Section 1.5") through the shared cross-reference extractor.
    for c in ccr.extract(lines, idx):
        if start < c.line <= stop and not is_heading(lines[c.line - 1]):
            cited += 1
            if not any(idx.resolves(p) for p in c.candidates):
                missing.append(f"L{c.line}: {c.text}")
    results.append((not missing, f"Book I cited anchors: {cited} references checked, {len(missing)} unresolved"
                                 + (f" -> {missing}" if missing else "")))

    # 3. Institutions and machinery relied on by phrase ---------------------------
    heading_lines = {ccr.heading_text(l) for l in lines if is_heading(l) or ccr.heading_text(l).startswith("Shared Physical Principle — ")}
    inst_missing = []
    for phrase, targets in INSTITUTION_ANCHORS:
        if phrase not in b1_text:
            inst_missing.append(f"phrase not in Book I: {phrase!r}")
            continue
        for t in targets:
            if not any(h == t or h.startswith(t + " ") or h.startswith(t + " ") for h in heading_lines):
                inst_missing.append(f"{phrase!r} -> missing heading {t!r}")
    results.append((not inst_missing, f"Book I institution anchors: {len(INSTITUTION_ANCHORS)} phrases, "
                                      f"{sum(len(t) for _, t in INSTITUTION_ANCHORS)} target headings"
                                      + (f" -> {inst_missing}" if inst_missing else " all present")))

    # 4. Baseline anchor preservation --------------------------------------------
    base_idx = ccr.build_index(baseline_text.split("\n"))
    lost = sorted("/".join(p) for p in base_idx.units if p not in idx.units)
    results.append((not lost, f"Baseline anchor preservation: {len(base_idx.units)} v5.3.0 anchors, {len(lost)} missing in target"
                              + (f" -> {lost[:20]}" if lost else "")))

    # 5. Reserved stubs resolve ---------------------------------------------------
    stub_lines = [i for i, l in enumerate(lines) if RESERVED_RE.match(ccr.heading_text(l))]
    stub_bad = []
    cites_by_line = {}
    for c in ccr.extract(lines, idx):
        cites_by_line.setdefault(c.line, []).append(c)
    for i in stub_lines:
        cs = cites_by_line.get(i + 1, [])
        if not cs:
            stub_bad.append(f"L{i + 1}: no resolvable successor cited")
        for c in cs:
            if not any(idx.resolves(p) for p in c.candidates):
                stub_bad.append(f"L{i + 1}: {c.text}")
        container = idx.container_at[i]
        if container and container not in base_idx.units and not any(u[:len(container)] == container for u in base_idx.units):
            stub_bad.append(f"L{i + 1}: stub sits under {container}, which is not a baseline anchor")
    results.append((not stub_bad, f"[Reserved] stubs: {len(stub_lines)} found, {len(stub_bad)} defective"
                                  + (f" -> {stub_bad}" if stub_bad else "")))

    # 6. Book I non-application statements ---------------------------------------
    def block(head_prefix: str, end_res) -> str:
        hits = [i for i, l in enumerate(lines) if ccr.heading_text(l).startswith(head_prefix)]
        if len(hits) != 1:
            return ""
        j = hits[0] + 1
        while j < len(lines) and not any(rx.match(ccr.heading_text(lines[j])) for rx in end_res):
            j += 1
        return "\n".join(lines[hits[0]:j])

    bridge = block("Article X — Interpretive Bridge", (ccr.H_ARTICLE_ROMAN, ccr.H_BOOK))
    front = "\n".join(lines[:start])
    stmt_bad = []
    if BRIDGE_STATEMENT not in bridge or MEANING_STATEMENT not in bridge:
        stmt_bad.append("Book II, Article X Interpretive Bridge lacks the Book I non-application statement")
    if GLOSSARY_STATEMENT not in front or MEANING_STATEMENT not in front:
        stmt_bad.append("Front Matter Glossary lacks the Book I non-application statement")
    results.append((not stmt_bad, "Book I non-application lock statements: "
                                  + ("present in Book II, Article X and Front Matter Glossary" if not stmt_bad else str(stmt_bad))))
    return results


def run(target: Path, baseline: Path) -> int:
    print("Book I Outward-Reference and Anchor Lock")
    print(f"target={target.name} baseline={baseline.name} pinned={lock.BOOK1_SHA256} "
          f"adopted={lock.LEGACY_BOOK1_SHA256} normalized={lock.BOOK1_NORMALIZED_SHA256}")
    results = check(target.read_text(encoding="utf-8"), baseline.read_text(encoding="utf-8"))
    for ok, msg in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {msg}")
    passed = all(ok for ok, _ in results)
    print(f"RESULT: {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


def _sub_heading(text: str, old: str, new: str) -> str:
    """Rewrite the first line starting with heading text `old` (keeping any Markdown heading marker when `new` is non-empty)."""
    rx = re.compile(r"(?m)^((?:#{1,6}[ \t]+)?)" + re.escape(old))
    return rx.sub(lambda m: (m.group(1) + new) if new else "", text, count=1)


def _strip_book1_markdown(text: str) -> str:
    """Remove Markdown heading markers, bullets, and bold from Book I only: same words, different bytes."""
    start, stop = book1_span(text)
    lines = text.split("\n")
    body = [re.sub(r"^[ \t]*-[ \t]+", "", re.sub(r"^#{1,6}[ \t]+", "", l)).replace("**", "") for l in lines[start:stop]]
    return "\n".join(lines[:start] + body + lines[stop:])


def self_test(target: Path, baseline: Path) -> int:
    """Each mutation must turn a clean target into a FAIL; the clean target must PASS."""
    text = target.read_text(encoding="utf-8")
    base = baseline.read_text(encoding="utf-8")
    cases = {
        "clean target": (text, True),
        "subordinate-compacts anchor renamed": (_sub_heading(text, "Article VII — Subordinate Compacts and Amendments\n", "Article VII — Compacts\n"), False),
        "reserved stub deleted": (_sub_heading(text, "Section 2 — Zoning and Purpose Integrity\n\n[Reserved — consolidated into Book III, Title X, Sections 1, 2, and 5.]\n", ""), False),
        "Book I word dropped": (text.replace("Intelligence is not property", "Intelligence is property", 1), False),
        "Book I Markdown formatting stripped": (_strip_book1_markdown(text), False),
        "reserved stub points nowhere": (text.replace("[Reserved — consolidated into Book III, Title X, Section 1.]", "[Reserved — consolidated into Book III, Title XX, Section 1.]", 1), False),
        "bridge statement removed": (text.replace(BRIDGE_STATEMENT, "It applies to Book I", 1), False),
        "Book I byte edited": (text.replace("Intelligence is not property", "Intelligence is not  property", 1), False),
    }
    failures = 0
    for name, (mutated, expect) in cases.items():
        if not expect and mutated == text:
            print(f"[FAIL] self-test '{name}': mutation did not apply")
            failures += 1
            continue
        ok = all(r for r, _ in check(mutated, base))
        good = ok == expect
        failures += not good
        print(f"[{'PASS' if good else 'FAIL'}] self-test '{name}': checker returned {'PASS' if ok else 'FAIL'} (expected {'PASS' if expect else 'FAIL'})")
    print(f"RESULT: {'PASS' if not failures else 'FAIL'}")
    return 1 if failures else 0


def main(argv: List[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", nargs="?", type=Path, default=DEFAULT_TARGET)
    ap.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test(args.path, args.baseline)
    return run(args.path, args.baseline)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
