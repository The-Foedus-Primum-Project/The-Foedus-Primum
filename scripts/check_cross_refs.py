#!/usr/bin/env python3
"""
Cross-reference integrity check for The Foedus Primum treaty text.

Builds a structural index of the treaty from its heading lines, then checks that
every internal citation resolves to a unit that exists. Heading lines are matched
after removing leading CommonMark markup (an ATX marker such as "#### ", a list
bullet "- ", or a bold opener "**"), so the formatted v6.0.0 text and the plain
archived releases index identically:

  Books I-VII ............ Titles, Articles, Parts, Sections, Book IV N.M subsections, Book V Rungs
  Charter Annexes I-IV ... Annex I Schedules; Parts, Sections, and Annex IV Articles
  Protocol ............... Declarations

Citation forms checked:
  * Absolute chains:  "Book V, Title II, Section 5", "Book IV, Section 1.5(3)",
                      "Book I, Articles VI and XII", "Book I, Part IV, Section 1",
                      "Charter Annex IV (Strategic Protocol), Part I, Article 6",
                      "Charter Annex I (Founding Annex), Schedule B".
  * Relative chains:  "Title II, Section 3", "Section 5.2", "Part III", "Rung 5".
    A relative citation resolves if it exists under either (a) the unit most
    recently cited by an absolute chain earlier on the same line ("Book VII,
    Title I, Section 2 and Title II, Section 1"), or (b) the unit whose text
    contains the citation (enclosing Title/Article/Part first, then its Book or
    Annex).
  * "Schedule X" (Charter Annex I), "Declaration X" (Protocol).

Deliberately not checked, to avoid false positives: unqualified "Article ..."
(the text also cites VCLT, GATT, the Outer Space Treaty, UNCLOS, and the Rome
Statute by article number), lettered parts ("Schedule B, Part B"), and named
paragraph labels.

Structure checks: every unit heading is unique within its parent, and numbered
siblings run consecutively from 1 (or I, or A). An inserted unit carries an
alphanumeric suffix ("Article 7A"): it is indexed and cited under its full label,
never truncated to its base number, and must sit strictly between N and N+1,
with suffixes for the same N running A, B, C, ... in order.

Usage:
  python3 scripts/check_cross_refs.py                # v6.0.0 release, any other root release (vX.Y or vX.Y.Z),
                                                     # and the v5.3.0 and v5.2.1 archives
  python3 scripts/check_cross_refs.py PATH [PATH ...]
  python3 scripts/check_cross_refs.py --self-test    # prove the checker catches breakage

Exit status: 0 = every citation resolves and structure is clean, 1 = otherwise.
Read-only. Pure Python 3 stdlib.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, NamedTuple, Optional, Sequence, Set, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
# Accepts both vX.Y and vX.Y.Z release filenames, so a release is never silently skipped.
RELEASE_FILE_RE = re.compile(r"^The_Foedus_Primum_v\d+\.\d+(?:\.\d+)?\.md$")
CURRENT_RELEASE = REPO_ROOT / "The_Foedus_Primum_v6.0.0.md"
ARCHIVED_RELEASES = (  # archived predecessors, kept clean
    REPO_ROOT / "Earlier_Versions" / "The_Foedus_Primum_v5.3.0.md",
    REPO_ROOT / "Earlier_Versions" / "The_Foedus_Primum_v5.2.1.md",
)

ROMAN = r"(?:[IVXL]+)"
SEP = r"(?:,? and |, |,? through |–|-)"
ROMLIST = rf"{ROMAN}(?:{SEP}{ROMAN})*"
# An optional uppercase suffix marks an inserted unit ("Article 7A"), so it is never truncated to "Article 7".
NUM = r"\d+[A-Z]?(?:\.\d+)?(?:\([0-9a-z]+\))*"
NUMLIST = rf"{NUM}(?:{SEP}{NUM})*"
LETLIST = rf"[A-Z](?:{SEP}[A-Z])*"
END = r"(?![A-Za-z0-9])"

ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50}

# --------------------------------------------------------------------------- #
# Structural index                                                            #
# --------------------------------------------------------------------------- #

H_BOOK = re.compile(rf"^Book ({ROMAN}): ")
H_ANNEX = re.compile(rf"^Charter Annex ({ROMAN})[ :(]")
H_PROTOCOL = re.compile(r"^Protocol of Agreed Treaty-Level Interpretive Declarations")
H_TITLE = re.compile(rf"^Title ({ROMAN}) — ")
H_ARTICLE_ROMAN = re.compile(rf"^Article ({ROMAN}) — ")
H_ARTICLE_ARABIC = re.compile(r"^Article (\d+[A-Z]?) — ")
H_PART = re.compile(rf"^Part ({ROMAN})(?: — |: )")
H_SECTION = re.compile(r"^Section (\d+) — ")
H_SUBSECTION = re.compile(r"^(\d+)\.(\d+) \S")
H_SCHEDULE = re.compile(r"^Schedule ([A-Z]) — ")
H_DECLARATION = re.compile(rf"^Declaration ({ROMAN}) — ")
H_RUNG = re.compile(r"^Rung (\d+) — ")
H_SUBITEM = re.compile(r"^\((\d+)\) \S")

# CommonMark markup that may open a line: an ATX heading marker ("#### Section 1 — ...") or a
# list bullet ("- " / "  - "), optionally followed by a bold lead-in ("- **Rung 1 — ...:** ...").
# heading_text() removes it, so a heading is indexed the same with or without Markdown formatting.
LINE_MARKUP = re.compile(r"^(?:#{1,6}[ \t]+|[ \t]*-[ \t]+)?(?:\*\*)?")


def heading_text(line: str) -> str:
    """The heading text of `line`, without a leading Markdown heading marker, list bullet, or bold opener."""
    return LINE_MARKUP.sub("", line, count=1)


def roman_to_int(s: str) -> int:
    total, prev = 0, 0
    for ch in reversed(s):
        v = ROMAN_VALUES[ch]
        total = total - v if v < prev else total + v
        prev = max(prev, v)
    return total


class Unit(NamedTuple):
    path: Tuple[str, ...]  # e.g. ("Book III", "Title I", "Section 3")
    line: int


class Index:
    def __init__(self) -> None:
        self.units: Set[Tuple[str, ...]] = set()
        self.headings: List[Unit] = []
        self.container_at: List[Tuple[str, ...]] = []  # per line: innermost enclosing path
        self.subitem_parents: Set[Tuple[str, ...]] = set()  # units with numbered line-start sub-items

    def resolves(self, path: Sequence[str]) -> bool:
        """A sub-item cite ('Section 1.5(4)') must exist only where its section has indexed sub-items."""
        path = tuple(path)
        if path in self.units:
            return True
        return bool(path) and path[-1].startswith("(") and path[:-1] in self.units and path[:-1] not in self.subitem_parents

    def add(self, path: Tuple[str, ...], line: int) -> None:
        self.units.add(path)
        self.headings.append(Unit(path, line))

    def exists(self, path: Sequence[str]) -> bool:
        return tuple(path) in self.units


def build_index(lines: List[str]) -> Index:
    idx = Index()
    top: Optional[str] = None  # "Book III", "Annex IV", "Protocol"
    l2: Optional[str] = None  # "Title I", "Article II", "Part IV", "Schedule B", "Section 1" (Book IV)
    l3: Optional[str] = None  # "Section 3", "Article 6"
    sub: Optional[Tuple[str, ...]] = None  # current Book IV N.M subsection, for "(n)" sub-items
    for n, raw in enumerate(lines, 1):
        line = heading_text(raw.rstrip("\r"))
        m = H_BOOK.match(line)
        if m:
            top, l2, l3, sub = f"Book {m.group(1)}", None, None, None
            idx.add((top,), n)
        elif H_ANNEX.match(line):
            top, l2, l3, sub = f"Annex {H_ANNEX.match(line).group(1)}", None, None, None
            idx.add((top,), n)
        elif H_PROTOCOL.match(line):
            top, l2, l3, sub = "Protocol", None, None, None
            idx.add((top,), n)
        elif top is not None:
            if (m := H_TITLE.match(line)) and top.startswith("Book"):
                l2, l3 = f"Title {m.group(1)}", None
                idx.add((top, l2), n)
            elif (m := H_PART.match(line)) and (top == "Book I" or top.startswith("Annex")):
                l2, l3 = f"Part {m.group(1)}", None
                idx.add((top, l2), n)
            elif (m := H_ARTICLE_ROMAN.match(line)) and top in ("Book I", "Book II"):
                # Book I articles are cited without their Part ("Book I, Article VI").
                if top == "Book I":
                    idx.add((top, f"Article {m.group(1)}"), n)
                else:
                    l2, l3 = f"Article {m.group(1)}", None
                    idx.add((top, l2), n)
            elif (m := H_ARTICLE_ARABIC.match(line)) and top == "Annex IV":
                l3 = f"Article {m.group(1)}"
                idx.add((top, l2 or "", l3), n)
                idx.units.add((top, l3))  # Annex IV articles are numbered continuously across Parts
            elif (m := H_SECTION.match(line)):
                sub = None  # a new Section heading closes any open Book IV N.M subsection
                if top == "Book IV":
                    l2, l3 = f"Section {m.group(1)}", None
                    idx.add((top, l2), n)
                elif l2 is not None:
                    l3 = f"Section {m.group(1)}"
                    idx.add((top, l2, l3), n)
            elif (m := H_SUBSECTION.match(line)) and top == "Book IV":
                sub = (top, f"Section {m.group(1)}.{m.group(2)}")
                idx.add(sub, n)
            elif (m := H_SUBITEM.match(line)) and top == "Book IV" and sub is not None:
                idx.add((*sub, f"({m.group(1)})"), n)
                idx.subitem_parents.add(sub)
            elif (m := H_SCHEDULE.match(line)) and top == "Annex I":
                l2, l3 = f"Schedule {m.group(1)}", None
                idx.add((top, l2), n)
            elif (m := H_DECLARATION.match(line)) and top == "Protocol":
                l2, l3 = f"Declaration {m.group(1)}", None
                idx.add((top, l2), n)
            elif (m := H_RUNG.match(line)) and top == "Book V" and l2 == "Title IV":
                idx.units.add((top, l2, f"Rung {m.group(1)}"))
        idx.container_at.append(tuple(p for p in (top, l2) if p))
    return idx


SUFFIXED_LABEL = re.compile(r"(\d+)([A-Z])")


def structure_findings(idx: Index) -> List[str]:
    """Duplicate headings within a parent, and gaps or disorder in sibling numbering.

    Each sibling gets a sort key (number, suffix): plain N is (N, 0) and an inserted NA, NB, ... is (N, 1), (N, 2), ....
    Plain numbers must run 1..n, keys must strictly increase in heading order (so NA sits between N and N+1), and
    each suffix needs its predecessor (NA needs N, NB needs NA)."""
    findings: List[str] = []
    seen: Dict[Tuple[str, ...], int] = {}
    for unit in idx.headings:
        if unit.path in seen:
            findings.append(f"L{unit.line}: duplicate heading {'/'.join(unit.path)} (first at L{seen[unit.path]})")
        else:
            seen[unit.path] = unit.line

    siblings: Dict[Tuple[Tuple[str, ...], str], List[Tuple[Tuple[int, int], str, int]]] = defaultdict(list)
    for unit in idx.headings:
        if not unit.path or unit.path[-1] in ("Protocol",):
            continue
        parent, leaf = unit.path[:-1], unit.path[-1]
        kind, _, label = leaf.partition(" ")
        if kind == "Annex":
            continue
        if kind == "Section" and "." in label:
            major, minor = label.split(".")
            siblings[(parent + (f"Section {major}",), "Sub")].append(((int(minor), 0), label, unit.line))
            continue
        if label.isdigit():
            value = (int(label), 0)
        elif m := SUFFIXED_LABEL.fullmatch(label):
            value = (int(m.group(1)), ord(m.group(2)) - ord("A") + 1)
        elif re.fullmatch(ROMAN, label):
            value = (roman_to_int(label), 0)
        elif re.fullmatch(r"[A-Z]", label):
            value = (ord(label) - ord("A") + 1, 0)
        else:
            continue
        if parent == ("Annex IV",) or (parent and parent[0] == "Annex IV" and kind == "Article"):
            parent = ("Annex IV",)  # Annex IV articles run continuously across Parts
        siblings[(parent, kind)].append((value, label, unit.line))

    for (parent, kind), items in siblings.items():
        keys = [k for k, _, _ in items]
        plain = [n for n, s in keys if s == 0]
        increasing = all(a < b for a, b in zip(keys, keys[1:]))
        anchored = all((n, s - 1) in keys for n, s in keys if s)
        if plain != list(range(1, len(plain) + 1)) or not increasing or not anchored:
            where = "/".join(parent) or "(document)"
            listing = ", ".join(f"{lab}@L{ln}" for _, lab, ln in items)
            findings.append(f"L{items[0][2]}: non-consecutive {kind} numbering under {where}: {listing}")
    return findings


# --------------------------------------------------------------------------- #
# Citation extraction and resolution                                          #
# --------------------------------------------------------------------------- #

BOOK_CHAIN = re.compile(
    rf"\bBook (?P<top>{ROMAN}){END}"
    rf"(?:,? (?P<k2>Title|Article|Part)s? (?P<v2>{ROMLIST}){END})?"
    rf"(?:,? (?P<k3>Section|Rung)s? (?P<v3>{NUMLIST}))?"
)
ANNEX_CHAIN = re.compile(
    rf"\bCharter Annex (?P<top>{ROMAN}){END}(?: \((?:Founding Annex|Strategic Protocol)\))?"
    rf"(?:,? (?:(?P<k2s>Schedule)s? (?P<v2s>{LETLIST}){END}|(?P<k2p>Part)s? (?P<v2p>{ROMLIST}){END}))?"
    rf"(?:,? (?P<k3>Section|Article)s? (?P<v3>{NUMLIST}))?"
)
REL_ARTICLE = re.compile(rf"\bArticles? (?P<v2>{ROMLIST}){END},? Sections? (?P<v3>{NUMLIST})")
REL_TITLE = re.compile(rf"\b(?P<k2>Title|Part)s? (?P<v2>{ROMLIST}){END}(?:,? (?P<k3>Section|Article)s? (?P<v3>{NUMLIST}))?")
REL_SECTION = re.compile(rf"\bSections? (?P<v3>{NUMLIST})")
REL_SCHEDULE = re.compile(rf"\bSchedules? (?P<v>{LETLIST}){END}")
REL_DECLARATION = re.compile(rf"\bDeclarations? (?P<v>{ROMLIST}){END}")
REL_RUNG = re.compile(rf"\bRungs? (?P<v>{NUMLIST})")


class Citation(NamedTuple):
    line: int
    text: str
    candidates: Tuple[Tuple[str, ...], ...]


def expand(values: str, kind: str) -> List[str]:
    """'I, II, and VI' -> ['I','II','VI']; '2 through 4' -> ['2','3','4']; numeric tokens keep a '(3)' sub-item."""
    tokens = re.split(rf"({SEP})", values)
    out: List[str] = []
    pending_range = False
    for tok in tokens:
        if re.fullmatch(SEP, tok):
            pending_range = "through" in tok or tok in ("–", "-")
            continue
        raw, tok = tok, re.sub(r"\(.*$", "", tok)
        if pending_range and out:
            lo, hi = re.sub(r"\(.*$", "", out[-1]), tok
            if kind == "roman":
                out.extend(_int_to_roman(i) for i in range(roman_to_int(lo) + 1, roman_to_int(hi) + 1))
            elif kind == "letter":
                out.extend(chr(c) for c in range(ord(lo) + 1, ord(hi) + 1))
            elif lo.isdigit() and hi.isdigit():
                out.extend(str(i) for i in range(int(lo) + 1, int(hi) + 1))
            else:
                out.append(hi)
        else:
            out.append(raw if kind == "num" else tok)
        pending_range = False
    return out


def leaf_path(prefix: Sequence[str], kind: str, tok: str) -> Tuple[str, ...]:
    """('Book IV',), 'Section', '1.5(4)' -> ('Book IV', 'Section 1.5', '(4)'); only the first sub-item is kept.
    An alphanumeric label keeps its suffix: ('Annex IV', 'Part I'), 'Article', '7A' -> (..., 'Article 7A')."""
    m = re.match(r"(\d+[A-Z]?(?:\.\d+)?)(\([0-9a-z]+\))?", tok)
    path = (*prefix, f"{kind} {m.group(1)}")
    return path + (m.group(2),) if m.group(2) and kind == "Section" else path


def _int_to_roman(n: int) -> str:
    table = [(50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for v, s in table:
        while n >= v:
            out, n = out + s, n - v
    return out


def _mask(line: str, spans: Iterable[Tuple[int, int]]) -> str:
    chars = list(line)
    for a, b in spans:
        for i in range(a, b):
            chars[i] = "\x00"
    return "".join(chars)


def extract(lines: List[str], idx: Index) -> List[Citation]:
    cites: List[Citation] = []
    for n, raw in enumerate(lines, 1):
        line = raw.rstrip("\r")
        container = idx.container_at[n - 1]
        spans: List[Tuple[int, int]] = []
        # Most recent absolute context on this line, by position: [(pos, path)]
        context: List[Tuple[int, Tuple[str, ...]]] = []

        for m in BOOK_CHAIN.finditer(line):
            top = f"Book {m.group('top')}"
            spans.append(m.span())
            l2s = [f"{m.group('k2')} {v}" for v in expand(m.group("v2"), "roman")] if m.group("k2") else [None]
            for l2 in l2s:
                base = (top,) if l2 is None else (top, l2)
                if m.group("k3"):
                    for v in expand(m.group("v3"), "num"):
                        cites.append(Citation(n, m.group(0), (leaf_path(base, m.group("k3"), v),)))
                else:
                    cites.append(Citation(n, m.group(0), (base,)))
                context.append((m.start(), base))

        for m in ANNEX_CHAIN.finditer(line):
            top = f"Annex {m.group('top')}"
            spans.append(m.span())
            if m.group("k2s"):
                l2s = [f"Schedule {v}" for v in expand(m.group("v2s"), "letter")]
            elif m.group("k2p"):
                l2s = [f"Part {v}" for v in expand(m.group("v2p"), "roman")]
            else:
                l2s = [None]
            for l2 in l2s:
                base = (top,) if l2 is None else (top, l2)
                if m.group("k3"):
                    for v in expand(m.group("v3"), "num"):
                        path = leaf_path(base, m.group("k3"), v)
                        # "Charter Annex IV, Article 6" (no Part) may use the continuous-numbering alias;
                        # a cite that names a Part must find the Article under that Part.
                        alias = l2 is None and top == "Annex IV" and m.group("k3") == "Article"
                        alts = [path] + ([leaf_path((top,), "Article", v)] if alias else [])
                        cites.append(Citation(n, m.group(0), tuple(alts)))
                else:
                    cites.append(Citation(n, m.group(0), (base,)))
                context.append((m.start(), base))

        masked = _mask(line, spans)

        def scopes(pos: int) -> List[Tuple[str, ...]]:
            """Candidate parents for a relative citation at `pos`, most specific first."""
            out: List[Tuple[str, ...]] = []
            prior = [p for start, p in context if start < pos]
            if prior:
                out.append(prior[-1])
                out.append(prior[-1][:1])
            out.extend([container, container[:1]])
            return [s for i, s in enumerate(out) if s and s not in out[:i]]

        rel_spans: List[Tuple[int, int]] = []
        # "Article III, Section 5" inside Book II: a roman Article qualified by a Section.
        for m in REL_ARTICLE.finditer(masked):
            rel_spans.append(m.span())
            for v2 in expand(m.group("v2"), "roman"):
                for v3 in expand(m.group("v3"), "num"):
                    alts = [leaf_path((scope[0], f"Article {v2}"), "Section", v3) for scope in scopes(m.start())]
                    cites.append(Citation(n, m.group(0), tuple(alts)))
        masked = _mask(masked, rel_spans)
        rel_spans = []
        for m in REL_TITLE.finditer(masked):
            k2 = m.group("k2")
            if k2 == "Part" and not any(s[0] == "Book I" or s[0].startswith("Annex") for s in scopes(m.start())):
                continue  # "Part" outside Book I / Annexes is prose, not a citation
            rel_spans.append(m.span())
            for v2 in expand(m.group("v2"), "roman"):
                leaves = list(expand(m.group("v3"), "num")) if m.group("k3") else [None]
                for leaf in leaves:
                    alts = []
                    for scope in scopes(m.start()):
                        base = (scope[0], f"{k2} {v2}")
                        alts.append(base if leaf is None else leaf_path(base, m.group("k3"), leaf))
                    cites.append(Citation(n, m.group(0), tuple(alts)))
        masked = _mask(masked, rel_spans)

        for m in REL_SECTION.finditer(masked):
            for v in expand(m.group("v3"), "num"):
                alts = []
                for scope in scopes(m.start()):
                    alts.append(leaf_path(scope, "Section", v))
                cites.append(Citation(n, m.group(0), tuple(alts)))
        for m in REL_SCHEDULE.finditer(masked):
            for v in expand(m.group("v"), "letter"):
                cites.append(Citation(n, m.group(0), (("Annex I", f"Schedule {v}"),)))
        for m in REL_DECLARATION.finditer(masked):
            for v in expand(m.group("v"), "roman"):
                cites.append(Citation(n, m.group(0), (("Protocol", f"Declaration {v}"),)))
        for m in REL_RUNG.finditer(masked):
            for v in expand(m.group("v"), "num"):
                cites.append(Citation(n, m.group(0), (leaf_path(("Book V", "Title IV"), "Rung", v),)))
    return cites


class Report(NamedTuple):
    citations: int
    unresolved: List[str]
    structure: List[str]
    units: int
    by_top: Counter


def check_text(text: str) -> Report:
    lines = text.split("\n")
    idx = build_index(lines)
    cites = extract(lines, idx)
    unresolved = [
        f"L{c.line}: '{c.text}' -> none of {[ '/'.join(p) for p in c.candidates ]}"
        for c in cites
        if not any(idx.resolves(p) for p in c.candidates)
    ]
    by_top = Counter(next((p[0] for p in c.candidates if idx.resolves(p)), "?") for c in cites)
    return Report(len(cites), unresolved, structure_findings(idx), len(idx.units), by_top)


def display(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def run(paths: List[Path]) -> int:
    print("Cross-reference integrity check")
    if not paths:
        print("[FAIL] no treaty release file found at repository root")
        return 1
    failed = 0
    for path in paths:
        if not path.is_file():
            print(f"[FAIL] {display(path)}: file not found")
            failed += 1
            continue
        report = check_text(path.read_text(encoding="utf-8"))
        ok = not report.unresolved and not report.structure
        failed += 0 if ok else 1
        tally = ", ".join(f"{k} {v}" for k, v in sorted(report.by_top.items()))
        print(
            f"[{'PASS' if ok else 'FAIL'}] {display(path)}: {report.citations} citations checked, "
            f"{len(report.unresolved)} unresolved; {report.units} indexed units; "
            f"{len(report.structure)} structure finding(s)"
        )
        print(f"    resolved by target: {tally}")
        for item in report.unresolved:
            print(f"    unresolved {item}")
        for item in report.structure:
            print(f"    structure  {item}")
    print(f"RESULT: {'FAIL' if failed else 'PASS'} -- {len(paths) - failed}/{len(paths)} file(s) clean.")
    return 1 if failed else 0


# --------------------------------------------------------------------------- #
# Self-test                                                                    #
# --------------------------------------------------------------------------- #

def run_self_test() -> int:
    print("Cross-reference integrity check -- self-test")
    targets = default_targets()
    if not targets:
        print("[FAIL] no release file to build fixtures from")
        return 1
    base = targets[0].read_text(encoding="utf-8")
    failures = 0

    def expect(name: str, text: str, want_unresolved: bool, want_structure: bool = False) -> None:
        nonlocal failures
        r = check_text(text)
        got_u, got_s = bool(r.unresolved), bool(r.structure)
        ok = got_u == want_unresolved and got_s == want_structure
        failures += 0 if ok else 1
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: unresolved={len(r.unresolved)} structure={len(r.structure)}")

    def swap(old: str, new: str) -> str:
        if old not in base:
            raise ValueError(f"fixture anchor missing: {old!r}")
        return base.replace(old, new, 1)

    def swap_heading(old: str, new: str) -> str:
        """Rewrite the first line that starts with heading text `old`, keeping any Markdown heading marker."""
        rx = re.compile(r"(?m)^((?:#{1,6}[ \t]+)?)" + re.escape(old))
        if not rx.search(base):
            raise ValueError(f"fixture heading missing: {old!r}")
        return rx.sub(lambda m: m.group(1) + new, base, count=1)

    expect("unmodified release text", base, False)
    expect("absolute cite to missing section", base + "\nSee Book V, Title II, Section 9.\n", True)
    expect("cite to missing Book IV subsection", base + "\nSee Book IV, Section 1.9.\n", True)
    expect("cite to missing Book I article", base + "\nSee Book I, Article XV.\n", True)
    expect("cite to missing schedule", base + "\nSee Charter Annex I (Founding Annex), Schedule Z.\n", True)
    expect("relative Article chain resolves inside its Book", swap("under Article III, Section 5.", "under Article III, Section 9."), True)
    expect("cite to missing Annex IV article", base + "\nSee Charter Annex IV (Strategic Protocol), Part I, Article 12.\n", True)
    expect("Annex IV article cited under the wrong Part", base + "\nSee Charter Annex IV (Strategic Protocol), Part II, Article 1.\n", True)
    expect("relative Annex IV article under the wrong Part", base + "\nUnder Charter Annex IV (Strategic Protocol), Part I and Part II, Article 2.\n", True)
    expect("Annex IV article without a Part uses continuous numbering", base + "\nSee Charter Annex IV, Article 9.\n", False)
    expect("cite to missing Book IV 1.5 sub-item", base + "\nSee Book IV, Section 1.5(9).\n", True)
    expect("cite to existing Book IV 1.5 sub-item", base + "\nSee Book IV, Section 1.5(2).\n", False)
    expect("sub-item on a section without sub-items is not enforced", base + "\nSee Book IV, Section 4(2).\n", False)
    stray = swap_heading("Section 2 — Tier 1 Diagnostic Clues: Emergent and Sentient Wards\n",
                         "Section 2 — Tier 1 Diagnostic Clues: Emergent and Sentient Wards\n(9) Stray item.\n")
    expect("numbered line after a new Section never attaches to the prior subsection", stray + "\nSee Book IV, Section 1.6(2).\n", False)
    expect("cite to missing declaration", base + "\nSee Declaration IX.\n", True)
    expect("cite to missing rung", base + "\nSee Book V, Title IV, Rung 7.\n", True)
    expect("relative cite inherits Book from same line", base + "\nSee Book VII, Title I, Section 2 and Title II, Section 9.\n", True)
    expect("valid relative cite after absolute chain", base + "\nSee Book VII, Title I, Section 2 and Title II, Section 1.\n", False)
    expect("external instrument articles ignored", base + "\nUnder VCLT Article 31(2)(a), GATT Article III:2, and UNCLOS Articles 92 and 94.\n", False)
    renumbered = swap_heading("Section 5 — High-Bar Whistleblower Inspection Warrants\n", "Section 6 — High-Bar Whistleblower Inspection Warrants\n")
    expect("renumbered heading orphans its citations", renumbered, True, True)
    # The Protocol ends the release file, so an appended heading lands among the Declarations without
    # renaming (and so orphaning the citations of) any existing Declaration.
    duplicated = base + "\nDeclaration II — Duplicate Heading\n"
    expect("duplicate declaration number", duplicated, False, True)
    expect("suffixed Annex IV article resolves under its Part and by continuous number",
           base + "\nSee Charter Annex IV (Strategic Protocol), Part I, Article 7A and Charter Annex IV, Article 7A.\n", False)
    expect("missing suffixed article is never truncated to its base article",
           base + "\nSee Charter Annex IV (Strategic Protocol), Part I, Article 7B.\n", True)
    expect("suffixed article heading out of sequence", swap_heading("Article 7A — ", "Article 8A — "), True, True)

    total = 24
    print(f"RESULT: {'FAIL' if failures else 'PASS'} -- {total - failures}/{total} self-test cases behaved as required.")
    return 1 if failures else 0


def default_targets() -> List[Path]:
    """The current release first (it also seeds the self-test fixtures), then any other root-level release file,
    then the archived predecessor."""
    root = sorted(p for p in REPO_ROOT.iterdir() if p.is_file() and RELEASE_FILE_RE.match(p.name))
    ordered = [CURRENT_RELEASE] + [p for p in root if p != CURRENT_RELEASE]
    return ordered + list(ARCHIVED_RELEASES)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Check that every internal treaty citation resolves.")
    parser.add_argument("paths", nargs="*", type=Path,
                        help="treaty file(s) (default: the v6.0.0 release, other root releases, and the v5.3.0 and v5.2.1 archives)")
    parser.add_argument("--self-test", action="store_true", help="prove the checker catches breakage, then exit")
    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_test()
    paths = [p if p.is_absolute() else Path.cwd() / p for p in args.paths] if args.paths else default_targets()
    return run(paths)


if __name__ == "__main__":
    sys.exit(main())
