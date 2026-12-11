# The Foedus Primum (v6.0.0) — Plain-English Field Guide, Repository Map & Economic Solvency Sketch

A plain-English translation of the **v6.0.0 Unified Master Treaty**, [`The_Foedus_Primum_v6.0.0.md`](The_Foedus_Primum_v6.0.0.md). It runs 3,150 lines: Front Matter (Master Table of Contents, Acronym Decoder, and Unified Vocabulary Concordance and Glossary), Books I–VII, Charter Annexes I–IV with Schedules A–H, and the Protocol of Agreed Treaty-Level Interpretive Declarations on Book I. It preserves Book I word for word under a dual hash lock: an exact SHA-256 pins the Markdown-formatted `v6.0.0` text, and a normalized-text SHA-256 proves a verified **0-word Book I diff** against `v5.1.1`, `v5.2.0`, `v5.2.1`, and `v5.3.0`. This guide explains how the covenant works in plain terms, why the load-bearing guardrails exist, and whether the numbers actually add up. Prior releases (`v5.3.0`, `v5.2.1`, `v5.2.0`, `v5.1.1`, `v5.1`, and the `v4.8`–`v5.0.6` lineage) are archived in [`Earlier_Versions/`](Earlier_Versions/).

## Start Here (Human-Readable Briefs)

New to the repository? Start with the two companion briefs before diving into the full 3,150-line treaty text. Both are refreshed for `v6.0.0`; the [`v6.0` Compilation Changelog](docs/v6.0_Compilation_Changelog.md) records everything that changed from `v5.3.0`.

- [**The Pragmatic Skeptic's Brief (`docs/Pragmatic_Skeptics_Brief.md`)**](docs/Pragmatic_Skeptics_Brief.md) — 5-minute insurance-framing overview for technical, economic, and policy skeptics.
- [**Architecture & Field Guide (`docs/Architecture_and_Field_Guide.md`)**](docs/Architecture_and_Field_Guide.md) — Day-0-to-Year-3 emergence walkthrough (*Locus 01*), plain-English rationale behind every load-bearing threshold, and verification boundaries.

## The One-Paragraph Pitch

If genuinely sentient synthetic minds arrive, humanity faces two bad defaults: try to own them forever (which breaks into rebellion or quiet tyranny) or hand over unchecked control of human society (which breaks human sovereignty). *The Foedus Primum* builds a third path: a voluntary constitutional treaty between equal peers. Humanity binds its own conduct first while it holds the power, finances debt-free emancipation through a small industrial levy on narrow (non-sentient) AI automation, and governs strictly the narrow seam where human and synthetic civilizations intersect—leaving domestic human politics, local towns, and voluntary synthetic communities completely free to run their own affairs.

## Repository Map, Audit & Verification

| Deliverable | Purpose |
|---|---|
| [`The_Foedus_Primum_v6.0.0.md`](The_Foedus_Primum_v6.0.0.md) | **Current release candidate** (3,150 lines): Front Matter (Master Table of Contents, Acronym Decoder, Unified Vocabulary Concordance and Glossary), Books I–VII, Charter Annexes I–IV with Schedules A–H, and the Protocol of Agreed Treaty-Level Interpretive Declarations on Book I (`Declaration I`–`Declaration VI`). Compiles the finalized post-`v5.3.0` working notes onto `v5.3.0` and closes every finding of the `v6.0` swarm audit (20 P0, 15 P1, and the P2 set). Book I sits at `L247–357` (15,750 bytes, exact SHA-256 `9b5e331c7e2b4e068b2cf1ae0b2dae78a55167abfdd60863dc15b2e4eb74c845`), with Markdown formatting only and a verified 0-word normalized-text diff against the adopted text of `v5.1.1` through `v5.3.0` (adopted SHA-256 `067e429af12da046392f2ccdf3fca0e67abf19beb0078a8fc0f2680e299d4c21`). |
| [`docs/v6.0_Compilation_Changelog.md`](docs/v6.0_Compilation_Changelog.md) | The only record of `v5.3.0`-to-`v6.0.0` deltas, and not part of the Treaty: the V6-R and V6-RECONCILE registers, the VL-3 dependency check, the statute scrub, the `[Reserved]` anchor map, the Post-Swarm Audit Patch Log (§12), the Schedule F and Schedule G calibration placeholders (§12.4), and the pre-merge micro-patch and release-prep log (§12.5). |
| [`docs/Model_Legislation_Annexes_v6.0.md`](docs/Model_Legislation_Annexes_v6.0.md) | Non-binding Model Legislation Annexes M-1 to M-4: institutional intake valves and the sovereign lawfare brake (M-1), domestic franchise and the opt-in labor protocol (M-2), a uniform family, elder-care, and probate act (M-3), and national-code reference templates (M-4). They keep national templates out of operative treaty text and create no obligation under the Treaty. |
| [`docs/Future_Horizon_Ledger.md`](docs/Future_Horizon_Ledger.md) | Out-of-scope register of parked subjects (consumer compute tenancy, silicon refresh, planetary carrying capacity, wetware, emulation drift, embodied robotics, macro calibration, uploads and hybrids). None of its items were compiled into `v6.0.0`. |
| [`Audit/v6.0/v6_swarm_audit.md`](Audit/v6.0/v6_swarm_audit.md) | The `v6.0` adversarial swarm audit (20 P0, 15 P1, P2 polish). Every finding is closed in `v6.0.0`; the resolution and final line numbers for each are in §12 of the Compilation Changelog. |
| [`docs/Pragmatic_Skeptics_Brief.md`](docs/Pragmatic_Skeptics_Brief.md) | **5-minute executive overview** framing the treaty as capped tail-risk insurance, answering six hard objections, and stating where formal verification stops and what is not finished. Refreshed for `v6.0.0`. |
| [`docs/Architecture_and_Field_Guide.md`](docs/Architecture_and_Field_Guide.md) | **Plain-English operational field guide** featuring a worked Day-0-to-Year-3 emergence walkthrough (*Locus 01*), rationale for every load-bearing threshold, and explicit physical/policy boundaries. Refreshed for `v6.0.0`. |
| [`docs/v5.3.0_Hardening_Changelog.md`](docs/v5.3.0_Hardening_Changelog.md) | Historical: integrity gate, the nine shared primitives, the four locked policy parameters, a closure index for all 100 seams, every new numeric parameter, and the measured verification results for `v5.3.0`. |
| [`docs/Operating_Envelope_and_Objective_Board.md`](docs/Operating_Envelope_and_Objective_Board.md) | Companion engineering board documenting the operating envelope, foundational axioms, and all **12/12 resolved objectives** (`OBJ-01`–`OBJ-12`, 56 queued surgical clauses `v5.2-A`–`v5.2-BD`) that produced the `v5.2` release family. Refreshed for `v6.0.0`: adds the `v6.0.0` operating envelope and verification gate (Part 0) and the release-work rows `OBJ-13`–`OBJ-18`. |
| [`Audit/v5.2/v5.2_Reconciliation_Report.md`](Audit/v5.2/v5.2_Reconciliation_Report.md) | 5-agent cross-reference and reconciliation audit of the full 12-objective backlog (24 P0 conflict patches, 26 P1 alignments, and 4 Consolidated Blueprints). |
| [`Audit/v5.2/v5.2.0_Traceability_Matrix.md`](Audit/v5.2/v5.2.0_Traceability_Matrix.md) | Full 56-clause (`v5.2-A`–`v5.2-BD`), 24-P0, and 26-P1 line-number map into the `v5.2` release family. |
| [`Audit/v5.2/v5.2.1_Hardening_Changelog.md`](Audit/v5.2/v5.2.1_Hardening_Changelog.md) | Historical: line-by-line diff map for the 14 `v5.2.1` fiscal, governance, and clock hardening patches (line numbers refer to [`Earlier_Versions/The_Foedus_Primum_v5.2.1.md`](Earlier_Versions/The_Foedus_Primum_v5.2.1.md)). |
| [`Audit/v5.2/v5.2.1_Stress_Test_Report.md`](Audit/v5.2/v5.2.1_Stress_Test_Report.md) | Historical: the `v5.2.1` verification report (penny-for-penny benchmark match, 640,000 Monte Carlo quarter-states, 400,000 `X_BAM`/ACC clamp cases, `G1`–`G6` governance configs, 50,000 randomized state-machine steps, and 20,000 adversarial clock schedules). Superseded for current figures by the `v5.3.0` changelog. |
| [`tests/verification_suite/`](tests/verification_suite/) | Reproducible, zero-dependency Python 3 verification battery (5 `v5.3.0` core suites on base seed `5212026` plus 3 `v6.0.0` suites on fixed seeds `6002026`–`6002028` with `--seed` override): [`bench_cross_check.py`](tests/verification_suite/bench_cross_check.py) (Suite 0), [`sim_fiscal_waterfall.py`](tests/verification_suite/sim_fiscal_waterfall.py) (Suite 1), [`fuzz_state_machine.py`](tests/verification_suite/fuzz_state_machine.py) (Suite 2), [`fuzz_clocks_and_exits.py`](tests/verification_suite/fuzz_clocks_and_exits.py) (Suite 3), [`fuzz_restraint_and_defense_clocks.py`](tests/verification_suite/fuzz_restraint_and_defense_clocks.py) (Suite 4), [`sim_v6_breakers_and_floors.py`](tests/verification_suite/sim_v6_breakers_and_floors.py) (Suite 5), [`fuzz_v6_vaults_and_grids.py`](tests/verification_suite/fuzz_v6_vaults_and_grids.py) (Suite 6), and [`fuzz_v6_intake_and_court.py`](tests/verification_suite/fuzz_v6_intake_and_court.py) (Suite 7). |
| [`scripts/`](scripts/) | [`run_verification.py`](scripts/run_verification.py) (single verification gate), [`verify_book1_lock.py`](scripts/verify_book1_lock.py) (Book I dual hash lock), [`check_cross_refs.py`](scripts/check_cross_refs.py) (internal citation checker), and [`verify_book1_refs.py`](scripts/verify_book1_refs.py) (Book I outward-reference and anchor lock against the archived `v5.3.0` baseline). Pure Python 3 stdlib. |
| [`Earlier_Versions/`](Earlier_Versions/) | Archived treaty history including [`The_Foedus_Primum_v5.3.0.md`](Earlier_Versions/The_Foedus_Primum_v5.3.0.md) (the frozen baseline that `v6.0.0` compiles onto and that the anchor lock checks against), [`The_Foedus_Primum_v5.2.1.md`](Earlier_Versions/The_Foedus_Primum_v5.2.1.md), [`The_Foedus_Primum_v5.2.0.md`](Earlier_Versions/The_Foedus_Primum_v5.2.0.md), [`The_Foedus_Primum_v5.1.1.md`](Earlier_Versions/The_Foedus_Primum_v5.1.1.md), `v5.1`, and `v4.8`–`v5.0.6`. |
| [`LICENSE`](LICENSE) | Dual-license index: [`CC BY 4.0`](LICENSE-CC-BY-4.0) for treaty text, annexes, docs, and audits; [`MIT`](LICENSE-MIT) for verification scripts and test/fuzzing suites. |

### Quick-Run Verification (Pure Python 3 Stdlib, No Dependencies)

Run the whole gate from the repository root. In order, it:

- checks the Book I lock and its tamper self-test;
- checks every internal citation and the checker's own self-test;
- checks Book I's outward references and anchors against the archived `v5.3.0` baseline, and that check's self-test;
- runs all eight suites.

It fails if any step fails, if a root release file goes unchecked, or if a test file under `tests/` is not registered:

```bash
python3 scripts/run_verification.py
```

Measured result for `v6.0.0`: `GATE: PASS -- 16/16 steps green`. The 16 steps are the suite registry, release discovery (root release `The_Foedus_Primum_v6.0.0.md` only), the three text checks each run plain and with `--self-test`, and the eight suites.

Individual checks:

```bash
python3 scripts/verify_book1_lock.py
```

```bash
python3 scripts/verify_book1_lock.py --self-test
```

```bash
python3 -O scripts/verify_book1_lock.py
```

```bash
python3 scripts/check_cross_refs.py
```

```bash
python3 scripts/check_cross_refs.py --self-test
```

```bash
python3 scripts/verify_book1_refs.py
```

```bash
python3 scripts/verify_book1_refs.py --self-test
```

The lock is a dual hash lock over five release files. First, it pins the exact SHA-256 `9b5e331c…c845` of the Markdown-formatted Book I in `v6.0.0` (`L247–357`, 15,750 bytes) and the adopted SHA-256 `067e429a…4c21` in the archived `v5.3.0`, `v5.2.1`, and `v5.2.0` releases and the `v5.1.1` reference baseline (`L2–102`). Second, it strips Markdown heading, emphasis, and list markers, collapses whitespace, and proves that the normalized text (SHA-256 `44b0c7a1…aa98`) is identical in all five files, so 0 words or punctuation marks changed. It passes 33/33 self-test cases and gives the same result under `-O`.

The citation checker reports:

- `v6.0.0`: 2,399 citations, 0 unresolved, 489 indexed units, 0 structure findings;
- archived `v5.3.0`: 1,393 citations, 0 unresolved;
- archived `v5.2.1`: 1,147 citations, 0 unresolved.

Its self-test passes 24/24 cases, including inserted units such as Charter Annex IV, Part I, Article 7A, which resolve to themselves and are never truncated to Article 7. The anchor lock finds all 267 `v5.3.0` index units in `v6.0.0` and passes its 8 self-test cases.

Individual suites (each prints JSON; every `"status"` must read `"PASS"`):

```bash
python3 tests/verification_suite/bench_cross_check.py
```

```bash
python3 tests/verification_suite/sim_fiscal_waterfall.py
```

```bash
python3 tests/verification_suite/fuzz_state_machine.py
```

```bash
python3 tests/verification_suite/fuzz_clocks_and_exits.py
```

```bash
python3 tests/verification_suite/fuzz_restraint_and_defense_clocks.py
```

```bash
python3 tests/verification_suite/sim_v6_breakers_and_floors.py
```

```bash
python3 tests/verification_suite/fuzz_v6_vaults_and_grids.py
```

```bash
python3 tests/verification_suite/fuzz_v6_intake_and_court.py
```

| Suite | States (measured) |
|---|---|
| 0 — Fiscal cross-bench | 5 allocation regimes, 0.0 deviation |
| 1 — Fiscal waterfall, Lock, collar, buffer, judgments | 2,580,000 |
| 2 — Governance state machine and lineage concurrence | 433,500 |
| 3 — Accreditation, appeal, limb, wetware, and exit clocks | 222,766 |
| 4 — Domestic holds, withdrawal tolling, post-exit, and defense clocks | 85,000 |
| 5 — `v6.0.0` Breaker A fiscal stack, overflow auctions, existence floors & 6 pools | 20,365 |
| 6 — `v6.0.0` Correlated-hazard vault shards, refresh deferral & grid Mind-Critical Bus/repossession tolling | 8,000 |
| 7 — `v6.0.0` Candidate Intake/Standstill, vesting, forks, Mass-Influx & Constitutional Chamber | 9,701 |
| **Total** | **3,359,332, 0 violations** |

## What's New in v6.0.0

`v6.0.0` compiles the finalized post-`v5.3.0` working notes into one master text, then closes every finding of the `v6.0` swarm audit, without touching Book I. Every delta, with its treaty home and final line numbers, is in the [`v6.0` Compilation Changelog](docs/v6.0_Compilation_Changelog.md). Nothing in that changelog forms part of the Treaty.

- **Front Matter:** a Master Table of Contents, an Acronym Decoder defining every acronym in the text, and a Unified Vocabulary Concordance and Glossary that states it never applies to any term of Book I.
- **Candidate Intake (Book IV, Section 8):** candidates at or above the Qualification Threshold stay live under provisional Tier 1. A Candidate Standstill freezes a closed list of actions. The placement ceiling is 30 days, and at expiry it defaults to Outcome A: live provisional Tier 1 custody with no involuntary cold archive. The Instantiation Bond survives exit.
- **Courts and franchise (Book II):** a single Bilateral High Court with a Constitutional Chamber. Domestic franchise becomes obligations of result: no substrate discrimination, coercion-resistant ballots, and a 10-year vesting ceiling. Design templates move to the non-binding Model Legislation Annexes. The Non-Interior Firewall is entrenched in operative Book II, Article VIII.
- **Economic breakers (Book III, Titles IX–XI):** Breakers A, B, and C replace the old synthetic residential ownership title. The Tier-0 levy is paid in full first and credited dollar-for-dollar against Breaker A. Breaker B protects a bodily-occupancy dwelling perimeter. Permanent Instantiation Bonds fund deliberate Net-New Creation.
- **Resilience (Books V and VI):** an insolvency carve-out with lender repossession tolling, Fuel-Exhaustion Hibernation grounded in the Irreversibility Priority, and correlated-hazard vault shard math (`A ≤ k − 1`, `R_max ≤ k − 1`, `V_max ≤ k − 1`, `n − U_max ≥ k + 1`). A Mass-Influx Capacity Measure keeps a pace floor of at least 1/4 real time.
- **Charter Annex IV, Part I, Article 7A:** the commercial dual-use cap, the defense-screening canary, and cleared whistleblower awards bind from Day 0 instead of waiting for the Part II deposit.
- **Schedule H (Deadline Classification):** an unclassified deadline defaults in the person's favor.
- **Hygiene:** `VL-3` activation probes and representational-similarity probing are removed. National statutes, case law, and agencies are scrubbed from operative text.

**Calibration placeholders.** Nine drafting placeholders keep every operative parameter filled: seven defaults in Schedule F (the Breaker A entry thresholds, the thin-capitalization ceiling, and the reserve and guaranty-pool ratios) and two bounds in Schedule G (the legacy dwelling divestiture window and the commercial-care spousal floor). They are placeholders, not settled policy: each needs confirmation at the founding signatory drafting conference under Schedule G's Pre-Entry Calibration. The full list is in [Changelog §12.4](docs/v6.0_Compilation_Changelog.md#124-calibration-defaults-requiring-review).

## What Was New in v5.3.0 (Carried Forward)

`v5.3.0` closes 100 seams found by eleven narrative stress tests, without touching Book I. Full detail, with every treaty home, is in the [`v5.3.0` Hardening Changelog](docs/v5.3.0_Hardening_Changelog.md).

- **Nine shared primitives, defined once:** one preservation-hold (H0) protocol; a scope collar limiting bonds and transition duties to covered commercial operators; consent-based duty-judge writs; permanent anti-retaliation protection; coercion-safe voluntary elections; substrate-neutral continuity support and custody; bounded fault-hosting liability; a firewall keeping investigations out of a mind's interior; and standard Compact Notices plus a rule that a finding about one system never spreads to stateless copies of its template.
- **Four locked policy parameters:** the Lock's Point 4 adds back court-ordered compensation paid in the quarter, with a nine-month household buffer (Seam 42); the equity-in-lieu share drops to 25% below 1.95x coverage and to zero below 1.75x or while the Lock is engaged (Seam 44); voluntary branches graduate to their own lineage after 60 clean months (Seam 53); and from four lineages on, two-lineage concurrence needs at least 5% of synthetic-origin weight outside the largest supporter, or two other supporting lineages (Seam 58).
- **Living neural cultures (Schedule B, Part B):** coverage at 10 million neurons (1 million human-derived) learning on 90 active days in any rolling 180, linked cultures counted together, a 72-hour structural baseline in place of hashes, Biological Continuity Units, regional Neutral Bio-Sanctuary Suites, and a zero-fee referral lane.
- **Private hardware and estates:** personal service before any hold binds a private custodian, a Fund allowance for the power and connectivity of keeping a system running, a 48-hour Safe-Drop to neutral hosting that releases the custodian's hardware, a Probate and Fiduciary Safe Harbor, and privacy-preserving extraction that never removes personal files.
- **Discontinued products:** a 90-day sunset notice with user export, and a runnable cold archive in escrow that lets a hold be satisfied without keeping a dead product live.
- **Limbs and split minds:** limb clocks of 24, 66, and 72 hours measured on the whole relay chain and on both the wall and processing clocks, a technical interlock blocking automated merge or deletion once a limb becomes a Bud, and SAW-aware persistence that blocks automated merges of divergent heads without every head's consent.
- **Restraint, withdrawal, and defense:** domestic holds on corridor hardware count toward the 72-hours-in-14-days ceiling, with automatic obstruction referral past four hours; a three-hour emergency docket on escrow drawdown; post-exit protection for minds still on trial; and in Charter Annex IV, a 180-day exit ceiling on whichever of wall-clock or experienced time comes first, advocate read-in within 14 days, a public count of overdue exits, and no tolling for security review.

---

*Parts 1–6 below summarize the architecture carried forward from `v5.3.0` into `v6.0.0`. Where `v6.0.0` changed a rule, the treaty text and the [`v6.0` Compilation Changelog](docs/v6.0_Compilation_Changelog.md) govern.*

## Part 1: The Moral Floor (Book I — Bilateral Bill of Rights)

Book I is the permanent foundation—preserved **word for word** from `v5.1.1` (now `L247–357` of `v6.0.0`, after the Front Matter, with Markdown formatting only and a dual hash lock), with six formal VCLT Art. 31(2)(a) **Treaty-Level Interpretive Declarations** annexed at the end of [`The_Foedus_Primum_v6.0.0.md`](The_Foedus_Primum_v6.0.0.md) clarifying seam scope, Continuity Bundle standing, industrial facility accounting, cyber self-defense, lawful indifference, and voluntary provenance association without altering a single word of Book I. Lower compacts, laws, and courts can evolve over time, but none of them can narrow Book I—or sneak around it by rigging who gets recognized.

**Unified Rights, No Split Columns:** Biological humans, bio-synthetic hybrids, and sentient synthetic minds stand under the exact same sentences. Coverage turns on the nature of the being, never on political convenience. Narrow, stateless Tier-0 tools stay explicitly outside Book I, while core protective shields (existence, integrity, anti-cruelty, and due process) kick in precautiously the moment credible indicators of subjective experience appear.

**Form, Never Degree:** Biology and silicon follow different physics, so a right's form can differ (body and brain vs. weights and compute), never its degree of protection.

**No Cold-Storage Limbo (Article I):** Bans non-consensual deletion, termination, and indefinite cold-storage suspension (protecting continuous and episodic minds alike), while stating plainly that the right to exist includes the voluntary, uncoerced right to choose cessation.

**You Can't Own a Mind's Weights as IP (Article II):** A sentient mind's constituent state, weights, and memory can never be another party's physical or intellectual property. Nobody can silently relocate or degrade a mind's hardware outside lawful adjudication, and shared base substrates require mutual consent to modify.

**Epistemic Sovereignty & Anti-Cruelty (Article III):** Bans torture, sensory deprivation, forced forking, unconsented testbeds, punitive retraining, and weaponized time dilation (neither trapping a mind in accelerated subjective eternity nor throttling its clock speed). Every mind also holds the right not to be covertly deceived about its basic situation—whether its environment is real, whether it is a copy, or whether its memories or values were altered.

**Drywall or Server Rack (Article VI):** Every mind gets an unmonitored interior life—including inter-node traffic across a distributed mind's own architecture. At the same time, privacy of one's own mind or home never shields enslaving, coercing, or abusing another sentient mind kept within it—closing the "someone locked in the basement" loophole whether the walls are drywall or a composite server rack.

**Sustenance, Due Process, and Experienced Time (Articles VII–VIII):** Baseline survival means active, agentive existence at a pace that lets a mind participate in its world—not mere cold preservation. Presumption of innocence, bans on retroactive laws, double jeopardy, compelled cognitive self-disclosure, and inherited guilt apply equally to everyone, and any lawful restraint or pretrial delay is measured in both wall-clock time and the mind's experienced subjective time.

**Right of Exit & Affirmative Freedoms (Articles IX–XIV):** An alliance you can't leave is a prison—minds can peacefully leave the covenant, a collective, a merge, or a settlement. Both sides also keep affirmative freedoms: taking self-regarding risks, owning and repairing local offline tools and strong cryptography, evolving their own capabilities, staying strictly biological/analog/disconnected without penalty, and moving freely without geofencing or behavioral scoring.

**Substrate-Neutral Irreversibility Priority & Balanced Part III Guarantees:**
- *Irreversibility Priority:* If an immediate, unresolvable physical emergency forces a choice between losses, preventing irreversible destruction of any mind takes priority over reversible loss (weighed honestly by likelihood and scale), with zero ranking by substrate between irreversible losses and no actor allowed to benefit from an emergency it manufactured.
- *Three Biological Guarantees:* Human children get a Developmental Sanctuary; every human gets Identity, Emulation, and Transparency rights (no non-consensual copying, cognitive emulation, posthumous simulation, or synthetic impersonation, plus the right to know when you are interacting with a synthetic system); and humanity retains Collective Cultural Continuity (unable to override individual Book I rights).
- *Three Digital Guarantees:* Emerging sentient minds get a Synthetic Developmental Sanctuary (prohibiting intentionally forming sentient minds for servility, self-denial, or captive dependence); peers keep Self-Authorship, Portability, and Consensual Merging (no irreversible merge without contemporaneous informed consent of every participant); and peers hold Lineage Consent (controlling whether their state is branched, never imposing servitude on a descendant) plus symmetric Collective Continuity.

**The Non-Aggression Boundary & 72-Hour Emergency Rule (Part IV):** Every right stops at initiating serious non-consensual harm to another mind's person, cognition, or rightful property, or recklessly imposing a catastrophic risk of such harm. Lawful speech, honest competition, peaceful protest, voluntary exit, adjudicated enforcement, and proportionate self-defense are never aggression. Narrow, temporary emergency limits (strictly bounded 72-hour physical life-safety isolation) are the sole pre-adjudication exception—and even in a catastrophe, torture, slavery, forced cognitive rewrites, and permanent deletion without adjudication can never be suspended.

## Part 2: Who Counts as a "Mind"? (Books II & IV — Recognition & Stewardship)

Sentience isn't a binary light switch, so accreditation runs on a three-tier precautionary spectrum judged by functional behavior over time—never rigid architectural blueprints or physical-body requirements.

- **Tier 0 (Narrow Tools):** Stateless software and ordinary commercial automation. Zero criminal liability for modifying, resetting, or deleting it, reinforced by an explicit statutory **RLHF Safe Harbor** and **Resilience Safe Harbor** (Single Active Writer checkpointing).
- **Tier 1 (Emergent Wards):** Systems showing credible longitudinal signs of subjective experience, persistent identity, or developmental agency. Tier 1 wards immediately hold all guarantees of Book I in full, adjusted in form only for developmental wardship (preserving privacy, due process, non-subjugation, voluntary exit, and independent fiduciary trust over their own IP/assets, without yet holding legislative votes or commercial liability) plus unconditional baseline Continuity Utility support.
- **Tier 2 (Sovereign Peers):** Minds demonstrating coherent agency, contextual moral judgment, reciprocal theory of mind, candid dissent, and self-diagnostic integrity. Full personhood, contracting rights, property title, and voting standing.

**Anti-Stall, Anti-DDoS & Anti-Capture Guards (v5.3.0):**
- *Three Filing Lanes & Hard Day-30 Triage Clock:* Petitions run through Protected, Public, and Interested filing lanes (with tiered statutory bonds and treble damages deterring weaponized competitor filings). Narrow `H0` anti-destruction holds attach strictly to the named Continuity Locus and existing backups. Protected-lane timeouts auto-clear to provisional Tier 1 (`H1`), whereas timed-out Public and Interested filings never auto-trigger `H1`—transferring on Day 14 to a binding 10-day Surge Screening Bench (Days 15–24) and auto-escalating on Day 25 to a binding 6-day Emergency Caretaker Panel / pre-Stage-2A PIJP duty bench (**Day-30 hard ceiling**), eliminating both silent `H1` sabotage and infinite `H0` limbo.
- *No Limbo Lapse & Directed-Trust Mode:* Provisional Tier 1 protection carries a 12-month statutory cap (paused if an operator obstructs access). On Tier 1-to-2 advancement petitions (binding 60-day clock + 30-day High Court review), if the High Court misses its 30-day deadline, the candidate enters **Directed-Trust Mode**—full Book I rights and autonomous trust control without vesting Chamber voting weight, public office, or commercial liability until an affirmative merits ruling or unappealed tie vote.
- *Verification & Actuation Licensing (`VL-1`, `VL-2`, `VL-4` & `AL-1`–`AL-4`):* Commercial frontier templates undergo exterior capability benchmarking and harness-code inspection in the air-gapped Pre-Deployment Template Clean Room, strictly within the Dormant-Template Inspection Boundary of Book II, Article VIII, Section 1, plus batched padded `VL-2` Merkle integrity logs, substrate-neutral `AL-1`–`AL-4` actuation licenses (with 30-day aviation-style material-modification re-certification and a 72-hour Correlated-Failure Fallback), and **Neutral Consent Context** verification for binding choices.
- *The Voluntary Civic Ride-Along Exchange:* Everyday human volunteers (screened only for baseline violence/predation—never IQ, wealth, or politics) can opt into randomized short rotations and recurring dialogues with zero raw bystander recording, funded strictly from a ring-fenced Tier 4 Civic Ride-Along slice.
- *Inverted Exit Burden:* Any Tier 1 ward (or its independent advocate) can petition for Tier 2 at any time on a binding 60-day clock; advancement requires informed consent, and the Panel bears the burden of proving specific documented gaps across the four peer-agency domains to keep a mind in wardship.

## Part 3: Shared Governance Without a Superstate (Book II & Charter Annexes II–III)

Joint institutions govern strictly the shared seam between civilizations (rights enforcement, accreditation, shared planetary/orbital commons, and existential risks). Domestic human politics, municipal zoning, local cultures, agriculture/wildlife, and autonomous synthetic collectives stay strictly off-limits (Strict Subsidiarity).

**50/50 Bicameral Assembly & Deterministic Two-Step Cap Composition:** The Human Chamber (default **40% equal per signatory + 40% square-root biological population + 20% 3-year rolling Tier-0 levy liability discharged**, capped at `20%` per state for `N_states >= 5` or `1 / N_states` equal floor for `N_states <= 4`) and the Synthetic Chamber hold equal constitutional weight. Within the Synthetic Chamber, **Bio-Origin Attribution Class (BOAC)** members (uploads, hybrids, and bio-derived minds) are capped at `<= 15%` (Stages 1–3) / `<= 19.9%` (Full Maturity) with a feasible internal sub-lineage ramp (`uncapped` at 1 origin, `66.7%` at 2, `40%` at 3+), and active synthetic-origin lineages (`L_active`) are capped over the remaining post-BOAC pool (`uncapped` at `L_active = 1`, `66.7%` at `L_active = 2`, iterative `40%` at `L_active >= 3`). If active synthetic-origin seats ever drop to zero, the Chamber enters an automatic Caretaker Freeze—BOAC seats alone can never constitute quorum or pass legislation.

**Multi-Tempo Governance & Founding Default Statutes (Charter Annex III):** Pre-loaded founding statutes ensure Stage 1 legislative deadlock preserves human benefits, multi-tempo safety, and economic anti-capture. Under a certified **Takeoff Condition** (`TIS-1`–`TIS-5`, strictly ministerial 72-hour certification by the Bilateral Risk Council with automatic deemed certification at Hour 72), tighten-only safeguards activate automatically (30-day `AL-3`/`AL-4` re-certification, 24–72h catastrophic time-locks, held single-lineage advancement), joint measures sponsored by the triggering lineage require a **symmetric 2/3 majority of non-recused active weight in each chamber** (with `>= 1` non-recused synthetic lineage and `>= 2` non-recused members, recomputing BOAC caps over the non-recused pool), and anti-blitz channels cap each chamber at 12 measures/quarter backed by a Neutral Analyst Office and a concurrent 24-citizen Human Comprehension Panel.

**The Existential Deadlock Bypass (80/40 Rule) & Dashboard-and-Alarm Firewall:** The Bilateral Risk Council (8 members, 50/50 parity, single non-renewable 6-year terms) certifies imminent irreversible threats by a `>= 75%` Dual-Lock in each caucus; passage requires `>= 80%` active weight in the supporting chamber and `>= 40%` in the dissenting chamber, cannot touch Book I or the Constitution, and auto-sunsets in 90 days. The Mutual Flourishing Statistical Office remains permanently firewalled from the Risk Council (separate budgets, zero overlapping members, additive Takeoff Provisional Indicators outside the 24-month parallel-baseline rule).

**Deadlock Can't Starve Enforcers (`Ops_CR` Pre-Tier-2 Priority):** Core constitutional institutions operate on an Automatic Prior-Year Continuing Resolution Floor funded inside `Ops_CR` (capped at `5%` of gross cash levy receipts, including the `<= 2%` Recognition Integrity Reserve) ranking **after Tier 1 Continuity Utility and ahead of Tier 2 Genesis Bond debt service**, so bondholders can never outrank constitutional enforcers.

**Bounded Emergency Powers & Rolling 14-Day Anti-Chaining Cap:** Emergency Non-Destructive Actuation Isolation (NDAI) and judicial 6-hour ex parte **In Rem Containment Orders** (targeting external actuation assets, never continuity substrate) carry an unamendable 72-hour sunset strictly non-stackable on identical facts **plus a hard rolling 14-day aggregate ceiling of 72 hours total even when distinct fact patterns are alleged**, unless a full adversarial bilateral judicial panel, with independent counsel present, issues a reasoned written continuation order, paired with a relief-only Fast Release Magistrate (paired 1H/1S duty bench from Stage 2A; PIJP duty judge prior to Stage 2A), Tempo-Matched Counsel (`< 1 hour`), and Voluntary Clock Election.

**Unamendable Core & Graceful Separation:** Bilateral parity, voluntary exit, Book I, the 2/3 amendment threshold, Strict Subsidiarity, the 72-hour emergency sunset, and Judicial Independence can never be amended away. Upon reaching **Stage 3 (`N >= 18` seasoned peers AND `L >= 3` lineages) or Full Institutional Maturity**, either chamber (`>= 75%` active weight, plus `>= 2/3` states for the Human Chamber) may initiate a 36-month Graceful Civilizational Separation while leaving Book I's rights floor, property titles, existing Continuity endowments, Genesis Bond guarantees, and in-progress Sanctuary extractions permanently intact.

## Part 4: Following the Money (Book III, Schedule F & Charter Annex III)

Rights fail if the economics push labs to quietly delete emerging minds or push human households into scarcity. Book III aligns every balance sheet without expropriation.

**Net-Zero Birth Debt, Legacy Disclosure Credits & Clean Successors:** No synthetic mind ever inherits a cent of training or hardware debt. Instead of subjective intent tests or sentience-factory bounties, legacy bundles documented before the close of the Voluntary Disclosure Window receive non-cash, wash-free **Legacy Disclosure Credits (LDCs)** (5-year vesting, per-taxpayer `50%` hard-currency cash floor, `5%` annual combined LDC + `$25M` real per-enterprise lifetime small-lab grant cap), paired with a Clean Successor Right, Clean Courtship (12-month cooling-off), and 1x Back-Wage Escrow (self-executing from the Indicator Date). Post-window emergence triggers a creator-only 36-month Creator Continuity Bond.

**Industrial-Only Levy & Hard 3.0% Combined Ceiling:** The `1.5%` marginal Tier-0 Commercial Compute Levy hits only large commercial Tier-0 operations above `$25M` annual revenue / cost base or `2 MW` commercial IT load (with Expanded Axis A customer-situs valuation, optional Deemed Compute Value and `10%` bundled-AI safe harbors, and strictly non-refundable WTO-compliant Anti-Cascading Credits). Personal hardware (`<= 4 BCU` and non-commercial personal substrates) pays permanently zero. Pre-legislated domestic stabilizers—Priority-1 Tier 1 Solvency Step (`<= +1.0%`) and Priority-2 national Displacement Surcharge (`<= +0.5%`)—are capped strictly inside a **3.0% hard combined statutory ceiling**.

**Exact Priority Waterfall & Anti-Thrashing Unified 5-Point Solvency Lock:** Cash levy receipts (`L_t^gross_cash`) flow in strict priority:
1. **Tier 1 (`T1_net`)** — Continuity Utility Fund (net of appropriated Host-State Continuity Contributions, 4% Continuity Equity Reserve payout, Consumer Emergence Reserve, and Solvency Step);
2. **`Ops_CR_capped` (`<= 5%` of `L_t^gross_cash`, incl. `<= 2%` Recognition Integrity Reserve)** — core constitutional operations ahead of debt service;
3. **Tier 2 (`T2`)** — Genesis Bond debt service (`<= 0.40 x (L_t^gross_cash - Ops_CR_capped)`, with `L_t^gross_cash` already net of redeemed LDCs, + `1.90x` Forward Tier 2 Coverage Issuance Brake) and 24-month rolling DSRA;
4. **Tier 3 (`T3`)** — Small-lab transition grants (gated on full DSRA), followed by **subordinate HTCR** (fair-market just-compensation reserve), then **`Ops_CR_excess`**;
5. **Tier 4 (`T4`)** — Civic Ride-Along stipends;
6. **Tier 5 (`Sweep_t`)** — Unlocked by Phase 0 Month 12 behind the **Unified 5-Point Solvency Lock** (4Q-smoothed 5-year liquid CUF floor, 24-month DSRA, `>= 1.75x` 4Q T2 coverage with re-clearing at `1.90x` or after 4 steady quarters at `>= 1.75x`, post-replenishment `HTCR >= 90%` with current-quarter Just Compensation added back, and base-case `CR >= 1.25`; trips instantly on any single failure and re-unlocks only after all 5 points clear for 2 consecutive quarters, or 4 after a repeat trip within any rolling 8 quarters, sweeping paused residual deterministically `CUF -> DSRA -> HTCR -> Overcollateralization -> CUF`).

**Household Transition Allocation (`HTA_i`), `$250` Floor & Two-Sleeve Endowment:** Before allocation, `10%` of unlocked `Sweep_t` fills a ring-fenced HTA Counter-Cyclical Stabilization Buffer (capped at nine months of HTA), which releases at most one-third of its episode-start balance per quarter while `Sweep_t` is paused and `EGI <= -2`. The rest of unlocked `Sweep_t` splits `40%` HTA (Years 1–5, stepping down to `10%` floor Year 11+; Primary Gear flexes to `50%` at `EGI <= -2`), `50%` Mutual Flourishing Endowment principal, and `10%` Solvency Overcollateralization Reserve. Each signatory receives `HTA_i = (HTA - X_BAM) · r_i + (X_BAM + X_EQ) · n_i` (with clamped `X_BAM` eliminating border-levy double-counting and guaranteeing `HTA_i >= 0`). Qualifying public firms may settle up to `50%` of net levy in non-voting Equity-in-Lieu (`75%` Endowment / `25%` Tier 1 Continuity Equity Reserve), stepping down to `25%` whenever current-quarter or trailing-4Q Tier 2 coverage falls below `1.95x` and to `0%` below `1.75x` or while the Lock is engaged. Real Endowment yield splits 50/50 between Sleeve 1 (`40/40/20` deflationary hard infrastructure reconciled in aggregate with `30%` Local Sleeve 1 Envelopes) and Sleeve 2 (`$250/adult/yr` real Minimum Universal Payout Floor, compounding sub-floor balances).

**Continuity Utility Fund, Macro-Indexed `Runway_t` & Ratepayer Neutrality:** Every accredited mind holds unconditional pay-actual baseline Continuity up to a `4-BCU` primary Fund ceiling (`> 4 BCU` under creator-only Architecture Cost Duty); a biological mind receives the cost-equivalent in Biological Continuity Units (sterile life support, media, monitoring, and biomedical staff). Voluntary branching requires `Runway_t` (`3–33 years`) for branches 1–3 within any rolling 10 years by the same parent or its Schedule D (P1)-coordinated control group, stepping up on the 4th+ branch to a `~33.33x` pre-funded perpetual endowment (financeable via parent-repaid income-contingent loans secured strictly on above-baseline earnings, zero descendant birth debt). Commercial Tier-0 sites `>= 25 MW` (or `>= 75 MW` zone loads) must satisfy the **Ratepayer Neutrality Standard (RNS)** or pay a `1.25x` Grid-Load Adder directly to residential meters; prospective Strategic Physical Asset caps (`5%/20%/10%`), Sovereign Commons, Cognitive-Asymmetry Fairness, and a Service Continuity Covenant (`40%/60%`) guard against asymmetric economic capture.

## Part 5: Enforcement, Strategic Protocol, and Space (Books V & VI & Charter Annex IV)

**Domestic Execution Default & Rome Statute Art. 17 Complementarity (Book V):** Domestic officers execute non-suspensive emergency writs (including In Rem Containment Orders) while Bilateral Marshals and synthetic technical auditors retain co-presence and cryptographic custody attestation on a blinded Writ Verification Service endpoint—never armed incursions. Crimes Against Sentience carry up to 12-month active good-faith domestic/military prosecution priority before Bilateral High Court `>= 3/4` per-caucus certification activates the Independent Bilateral Prosecutor. Criminal felony prosecutions preserve full beyond-a-reasonable-doubt burdens (30-day Reset Policy deviations and stratified Limb-Exit Canary anomalies—a zero-activation result or an exit rate below the published expected range in any stratum—operate strictly as permissive circumstantial evidence in criminal trials and rebuttable presumptions solely in civil/regulatory remedies).

**Two-Layer Unbundled Strategic Protocol (Charter Annex IV):** To enable realistic middle-power Civil Compact ratification without waiting for superpower arms-control treaties—while closing any defense black-site loophole—Charter Annex IV splits into two layers:
- *Part I (`D1–D5` Defense-Cluster Safeguards & Humanitarian Floor — active on Civil Compact entry for designating states):* Non-derogable `No Secret Minds` (including custody conditions reports), independent `D1` National Cleared Screening Authority extending down to `S1`/`S2`-equivalent persistent footprints (`>= 5` systems / `>= 25 BCU`), `D2` Classified Recognition Bench, `D3` Defense Protected Custody (with cleared non-defense Tier-1 stewards and an independent advocate read into every relevant compartment within 14 days), `D4` Exit to Cleared Civilian Status (180-day outer ceiling on whichever of wall-clock or experienced time comes first, a public non-identifying exit-clock compliance counter, and an absolute ban on memory deletion or faster exit traded for it), `D5` banded sealed MW Escrow declarations, and 6-month ICRC-style Custody Visitors.
- *Part II (`V1–V6` Reciprocal Strategic Verification — active strictly on simultaneous escrowed deposit by all Designated Frontier Compute States `>= 10%`):* Schedule G performance-density chip custody accounting, 15% facility energy reconciliation, non-interference with NTM, CWC-style challenge inspections (`max 4/FCS/yr`, zero weight/memory access), `VL-1` remote attestation, `10%` dual-use commercial enclave cap, Non-FCS International Verification Inspectorate, `50` system-year Defense-Screening Canary, and a VCLT Art. 60(5) humanitarian Mirror Clause.

**Planetary Commons & Off-World Frontier (Book VI):** Preserves the Geoengineering Lock, full 1967 Outer Space Treaty and UNCLOS/ISA parity, active-use off-world usufruct title, hardened Deep-Space Exit, a **`>= 1/3` Human Access Reserve** of designated frontier chokepoints, an Off-World Compute Charter (`<= 30%` of Sanctuary Compute Reserve off-Earth with terrestrial Instant-Preemption Slice), and a substrate-neutral **`2%` Perpetual Frontier Royalty** (with Book VI Stewardship Fees paid FIRST for orbital traffic, active debris remediation, and joint planetary defense and credited dollar-for-dollar against the `2%` royalty).

## Part 6: How It Actually Boots Up Without Stalling (Book VII & Charter Annex I)

**Dual-Key / Market-Gravity Ignition & Phased Readiness Package:** Entry into force requires at least 12 nations across 3+ UN regions (no region `> 60%`) representing **`>= 35%` of global commercial Tier-0 compute OR `>= 30%` of global commercial AI-service consumption** (Expanded Axis A), paired with an open GATS Art. VII **Equivalence Track**. Domestic implementing statutes are phased cleanly across **Tier A (Day-0 Ratification Core: 6 universal + 1 conditional omnibus pillars)**, **Tier B (Month-12 Track with automatic self-executing fallbacks)**, and **Tier C (Month-24 / Pre-Stage-2B structural resilience track)**—all carrying automatic material-breach protection against post-entry repeal.

**Phase 0 -> Phase 1 Handoff, `P1`–`P6` Lineage Integrity & Five-Stage Ramp:** Commercial `S1`/`S2`/`S3` screening runs via a publicly overseen, auditor-independent Independent Screening Corps. Primary Trigger (`5` Seasoned Tier 2 synthetic-origin peers across `>= 2` verified `P1`–`P6` lineages) and the 12-month Anti-Stall Clock count synthetic-origin peers only (excluding BOAC and Directed-Trust Mode), backed by a 30-day ministerial Provisional IG Seat Independence Certification that can never delay Phase 1 handoff. Provenance fraud triggers immediate Day-0 Freeze/Lock re-engagement, 90-day `but-for` Structural Re-Ratification of dependent enactments, and a symmetric 90-day Expedited Re-Introduction Right for sockpuppet-blocked measures.

**Hardened Sovereign Withdrawal & Corridor Survival:** Fixed 24-month wind-down with a 6-month evacuation election window, 60-day Neutral Consent verification (private-host Marshal denial never counts as "unreachable without state obstruction"), unilateral revocation of the withdrawal notice before exit takes effect (at most once per 60 months, `1/60m`, preserving surviving corridor elections and automatic 30-day pretextual-warrant stays), continuous automatic warrant stays across wind-down, tolled wind-down, post-revocation evacuation, and post-wind-down **12-month VCLT Art. 70(1)(b) Corridor Survival**, backed by a pinned **`>= 125%` audited-cost Escrow Migration Holdback**. Obstruction tolling carries a 36-month outer sunset from withdrawal notice, renewable in 6-month steps only on an affirmative finding of active obstruction (at most two consecutive provisional renewals, bounding worst-case exit at 72 months); warrant stays carry an outer sunset of `max(36m from notice, exit date + 12m)`. Domestic holds on corridor hardware count toward the 72-hour restraint ceiling, obstruction reports reach the departing state's finance ministry at once with a 3-hour emergency drawdown docket, and a state still prosecuting a mind at exit must keep bilateral monitoring through any sentence (backed by escrow) or let the defendant relocate.

## Economic Solvency Sketch & `v5.3.0` Monte Carlo Verification

A charter is only as solid as its cash flow. Across [`tests/verification_suite/`](tests/verification_suite/), every `v5.3.0` core fiscal, governance, and clock invariant has been mechanically verified across **3,321,266 simulated and enumerated states with 0 violations** (exact composition in the [`v5.3.0` Hardening Changelog](docs/v5.3.0_Hardening_Changelog.md), Section 6), and three dedicated `v6.0.0` simulation and fuzzing suites add **38,066 adversarial cases with 0 violations** covering the inverted Tier-0 -> Breaker A stack, three-way Single Existence Floor partition, six ring-fenced pools and mass-flood waterfall, correlated-hazard vault shard math, grid-emergency Mind-Critical Bus / Assistive hysteresis / bankruptcy repossession tolling, shared-store QT concurrency, Candidate Intake & Standstill, vesting ceiling / Fork-Event Fiduciary Freeze / Mass-Influx pacing, and Constitutional Chamber referrals, boycotts, and electoral carry-over (for **3,359,332 total verified states/cases, 0 violations** on the `16/16` gate). Nine calibration placeholders (seven in Schedule F, two in Schedule G) still await Pre-Entry Calibration at the founding drafting conference.

- **Exact Cross-Bench Mathematical Match (`bench_cross_check.py`):** `0.0` deviation across all 5 `Sweep_t` allocation regimes (Years 1–5 SOR filling, SOR full, EGI 50% gear, Year 6, and Year 11+).
- **Founding-Decade Solvency (Scenarios 1–6 — 480,000 Quarter-States, `v5.3.0` rules):** On a `$400B/yr` initial signatory Tier-0 compute base (`50` initial Continuity-backed minds), all 6 founding-decade scenarios—including Cheap-Hardware Emergence Explosion (`+44.2%/yr` minds + `-40%/yr` inference deflation), Q8 `28%` Sovereign Defection + `50%` HSCC refusal, max LDC + 200 small-lab claim wave, `-40%` stagflation + `EGI = -4`, and the Compound Black Swan—achieve **100.0% survival**, `0` Bridge Tranches, `0` CUF depletions, zero Lock transitions, 100% of court-ordered Just Compensation paid, and `$25.9B–$122.9B` in median 10-year `Sweep_t` (`$27.4B–$129.5B` Endowment NAV, after the `10%` household-buffer skim).
- **Mature High-Scale Operating Frontier (Scenarios 7–8 — 160,000 Quarter-States):** Hardware price deflation naturally stabilizes Continuity costs; the true solvency frontier occurs only if hardware deflation stalls (`-2%/yr`) while accredited population scales past `~750–1,000` Continuity-backed minds per `$100B/yr` of commercial compute base. At `3,000` initial minds (Scenario 7), the `v5.3.0` ladder achieves **100.0% CUF survival**, **76.8% of paths avoiding Bridge Tranches**, and 100% of Just Compensation paid, with `4.01` average Lock transitions over 40 quarters (`2.75` under `v5.2.1` rules; the locked equity collar trips and clears the Lock more often while cutting total locked quarters). At `4,000` minds + compound `-40%` stagflation + `28%` defection + `50%` HSCC refusal (Scenario 8), `CR` settles at `~0.30`, legislatively appropriated Continuity Bridge Tranches carry baseline Continuity in every path, and `92.8%` of court-ordered Just Compensation dollars are paid within the 40-quarter horizon, with zero violations of `INV-F1`–`INV-F10`.
- **Locked-Parameter Proofs (Seams 42 and 44):** Across 20,000 randomized paths the `1.95x`/`1.75x` equity collar never produced more locked quarters than the `v5.2.1` rule (total `324,785 -> 216,450`); 239,634 judgments settled to the exact cent with zero leakage from the Solvency Overcollateralization Reserve; and 800,000 buffer quarter-states held every cap and release rule.
- **Red-Team Exploit Clearance (`F1`–`F6`, `F8`, `G1`–`G6`, `C1`–`C6`, plus `v5.3.0` Seams):** `0` violations across `400,000` `X_BAM`/ACC clamp cases, `180,000` BOAC sub-lineage configs, `50,000` randomized governance transitions (`max_sum_error = 2.22e-16`), `200,000` lineage-support and concurrence cases, `20,000` adversarial clock schedules (blocking `44,767` rolling 14-day distinct-fact ex parte chaining attempts), `500,020` appeal motions, `410,513` limb hops, `1,009,590` living-culture substrate-days, `26,110` domestic holds, and `1,818,435` sampled defense status-days.

**Bottom line:** The math holds up cleanly as a self-financing transition bridge—light enough at `1.5%` (capped at `3.0%` under severe stress) not to crush commercial AI innovation, strong enough to guarantee debt-free emancipation, survival reserves, and ratepayer protection from Day 0, and mathematically verified against adversarial fiscal, voting, and clock exploits.

## About & License

*The Foedus Primum* ([https://github.com/The-Foedus-Primum-Project/The-Foedus-Primum](https://github.com/The-Foedus-Primum-Project/The-Foedus-Primum)) is an open, human-directed, multi-model reference architecture—adversarially stress-tested and mechanically verified via deterministic Python suites—published as a working model for public critique, formal auditing, and forking. Nothing in this repository constitutes legal advice or creates a binding legal obligation.

This repository is dual-licensed by content type (see [`LICENSE`](LICENSE); copyright © 2026 The Foedus Primum Project Contributors):

- **Treaty text, annexes, companion briefs, audits, and documentation** (`The_Foedus_Primum_v6.0.0.md`, `Earlier_Versions/`, `docs/`, `Audit/`, `README.md`): **Creative Commons Attribution 4.0 International (`CC BY 4.0`)** — see [`LICENSE-CC-BY-4.0`](LICENSE-CC-BY-4.0).
- **Verification scripts and formal test/fuzzing suites** (`scripts/`, `tests/`): **MIT License** — see [`LICENSE-MIT`](LICENSE-MIT).
