# The Foedus Primum v6.0.0 — Architecture & Field Guide

> - **Treaty text:** [`The_Foedus_Primum_v6.0.0.md`](../The_Foedus_Primum_v6.0.0.md)
> - **Book I:** dual-locked at L247–357 (111 lines, 15,750 bytes): the exact SHA-256 `9b5e331c7e2b4e068b2cf1ae0b2dae78a55167abfdd60863dc15b2e4eb74c845` seals the Markdown-formatted `v6.0.0` text, and a normalized-text SHA-256 (`44b0c7a1…aa98`) proves 0 words changed against the adopted text archived in `v5.1.1` through `v5.3.0`
> - **Verification gate:** `GATE: PASS -- 16/16 steps green` (`python3 scripts/run_verification.py`)
> - **Cross-references:** 2,399 internal citations resolved, 0 unresolved, across 489 indexed units

This is the companion guide to [The Pragmatic Skeptic’s Brief](Pragmatic_Skeptics_Brief.md). The Skeptic’s Brief argues that a standby framework beats improvising in a crisis. This guide shows how the `v6.0.0` treaty works. Part I walks the stack Book by Book. Part II follows one system from Day 0 to Year 3. Part III explains why the load-bearing numbers sit where they do. Part IV separates what formal verification proves from where physics and politics take over. Every rule described here is in the treaty text. The [`v6.0` Compilation Changelog](v6.0_Compilation_Changelog.md) maps every change since `v5.3.0` to its treaty home, and [Operating Envelope & Objective Board](Operating_Envelope_and_Objective_Board.md) lists the operating bounds and open work.

## Part I — The v6.0.0 Stack, Book by Book

`v6.0.0` makes no change to the words of Book I; it adds Markdown formatting only. It adds a set of exterior engineering primitives to Book II and routes every later Book through them. The design rule throughout is simple. The law reads exterior facts: meters, logs, leases, keys, power, and money. It never reads a mind's interior.

### Book I and the Meaning Lock

Book I (the Bilateral Bill of Rights and Affirmative Freedoms) is sealed. On every run the gate checks its exact bytes against the pinned hash and its normalized text against the adopted text archived in `v5.1.1` through `v5.3.0`. Three locks stop Book II or later material from quietly re-reading it:

* **The Meaning Lock (Book II, Article X, Section 3).** Book I's meaning is fixed by its own text, its Interpretive Protocol, and the Vienna Convention rules of interpretation. Every Book, Article, Section, Schedule, Annex, and institution that Book I names stays at the same designation. Where content moved, a reserved notice names its successor. No glossary, bridge, compact, or model annex modifies Book I or applies to it.
* **The Natural-Person Interpretive Bridge (Book II, Article X, Section 1).** "Natural person" and "synthetic person" are defined for Books II through VII only. The bridge does not define or apply to any term of Book I; "biological human" keeps the meaning it had when Book I was adopted.
* **The Glossary's Book I Non-Application Lock.** It repeats the same rule for the front-matter Concordance and Glossary. The gate's `verify_book1_refs.py` step checks that both lock statements are present, that Book I's 5 cited anchors and 8 institution names still resolve, and that the 2 reserved stubs point somewhere.

### Book II — The Firewall and the Eight Exterior Primitives

**Book II, Article VIII (F1, the Non-Interior Firewall)** is the foundation of the stack:

* **The Dormant-Template Inspection Boundary and the Pre-Deployment Template Clean Room (Book II, Article VIII, Section 1).** Interior inspection is lawful only on a dormant template, and only before the earliest Indicator Date, flagged status, hold, intake referral, or Qualification Threshold crossing.
* **The Exterior Metadata Safe Harbor (Book II, Article VIII, Section 2).** Items (a) through (g) list the exterior records regulators may use: hashes and Merkle roots, sealed page-write counts, compute-step counters, Single Active Writer lease and lineage identifiers, harness measurements, provenance tags, and content-free deletion tombstones. Anything computed from parameter or activation values is interior.
* **Decrypt-to-run escrow (Book II, Article VIII, Section 3).** Sealed state may be decrypted only into an attested Revival Runtime that emits no plaintext of the interior. Each runtime needs at least two independent hardware attestation roots from unaffiliated vendors that are not subject to the same sovereign's compulsory key-disclosure jurisdiction.
* **The non-waivable courtroom firewall (Section 4)** keeps interior evidence out of court.
* **The output-reconstruction ban (Section 5)** forbids any weight, activation, or similarity probe on a Continuity Bundle, an active flagged locus, or a candidate at or above the Qualification Threshold, "whether consented to or not."
* **Section 6** makes the Article non-reservable and places it in the Unamendable Core (Book II, Article VII, Section 3) at the eternity tier.

**Book II, Article IX (F2 through F8)** turns the remaining hard problems into exterior rules:

* **F2, the single clock (Book II, Article IX, Section 1).** Every grace window, worker time-to-live, edit staging window, and intake clock runs on one exterior compute-step clock, the Qualification Threshold (QT). QT is a grace window, not a finding about any interior. Below QT, uncommitted history is a person's own remembering or forgetting. At or above QT, or wherever history is unattested, a protective presumption of full Book I personhood applies.
  * The Bilateral Marshal Service publishes a free, open-source, hash-chained QT Meter, so a household or university rig attests itself.
  * Crash-recovery point objectives are fixed independently of QT, so no recovery tolerance borrows the grace window.
* **F3, minting parity (Section 2).** (a) Net-New Creation can be paused. (b) Restoration or Registration of an Existing Person never is. A principal who claims restoration status (class (b)) bears the burden of proof; failing that proof, the locus is treated as Net-New Creation for the purpose of the bond, while the person keeps every protection of Book I.
* **F4 (Section 3).** Transferee liability is capped above the Single Existence Floor, and an innocent fork made after an offense carries no criminal guilt.
* **F5 (Section 4).** Interior invariance: no legal consequence turns on interior content.
* **F6 (Section 5).** Any contract that conditions a benefit on an interior edit, merge, prune, or rollback is void. An Interior Advocate, the Neutral Consent Context, and Beneficiary-Adverse Scrutiny protect every high-stakes election.
* **F7 (Section 6).** "Power is sacred, network is not." Six ring-fenced pools are kept apart: the Existence Reserve, the Net-New Creation Reserve, the Mutual Floor Guaranty Pool, the Mutual Long Sleep Guaranty Pool, the Intake Seed Backstop, and the Host-Tenancy Compensation Reserve. The fiscal circuit breaker reads only the Net-New Creation Reserve, so a creation slowdown can never starve an existing person.
* **F8, clock and status algebra (Section 7).** Five rules govern every clock:
  * (a) deadlines toll asymmetrically in the person's favor, under Schedule H;
  * (b) restoration is not creation;
  * (c) status is settled before wake;
  * (d) a missed deadline defaults in a fixed order: first, nothing whose effect is irreversible harm takes effect; second, the status quo holds;
  * (e) every standstill names its end state.
* **Section 8** sets the order of precedence among the primitives.

**Governance machinery.**

* Votes are recorded, with strict two-chamber parity and a universal anti-boycott quorum (Book II, Article III, Section 6).
* The Bilateral High Court's Constitutional Chamber holds exclusive jurisdiction over whether a measure touches bedrock. It applies a three-part Bedrock Test with eternity, concurrent, and schedule tiers (Book II, Article V, Section 4).
* One-third of either chamber can refer a measure. Referral is non-suspensive by default (Book II, Article V, Section 5).
  * A 14-day admissibility filter applies. A measure is suspended only if the claim states a genuine bedrock breach and shows a plausible risk of irreversible harm. An even split on a claim under Book I, Book II, Articles VIII and IX, or an existence floor, or a failure to rule within the 14 days on any referral, escalates to a two-human, two-synthetic panel that rules within 72 hours.
  * Each chamber has at least three suspension-seeking referrals per session, and dismissed referrals count. No cap applies to claims under Book I or Book II, Articles VIII and IX.
* Any seat still empty on Day 90 is filled by same-substrate sortition, and every recusal is filled one-for-one from the same substrate (Book II, Article V, Section 6).
* A referral not decided by Day 120 fails closed under the F8 ordered default, never into enactment (Book II, Article V, Section 7). If a general election falls while the referral is pending, or within 60 days after Day 120, the referral and any suspension carry over to the new legislature.
* Courts of last instance must refer bedrock questions (Section 8). A Signatory may also take an advisory path through a Constitutional Compatibility Declaration, which is never a reservation.

**Domestic franchise (Book II, Article XI).**

* Wherever a Signatory extends a franchise, it does so without substrate discrimination: one person, one vote (Section 1).
* Ballots must be coercion-resistant: no one can verify a voter's choice, even with the voter's help (Section 2).
* Any Civic Maturation Period stops at an absolute 10-year vesting ceiling from attested registration, with no resets (Section 3). Only a freely elected Long Sleep tolls it.
* Franchise attaches only to Accredited Domicile (Section 4).
* No interim order can suspend a person's franchise while a challenge is pending. Franchise falls only to a final judgment under the Exterior Control Test (Section 5).
* Legislative design stays domestic, with optional Model Legislation Annexes (Section 6).

### Book III — The Three Breakers and Layer-1 Parity

Book III keeps the Tier-0 Commercial Compute Levy, the Genesis Bond Facility, the Unified 5-Point Solvency Lock, and the Mutual Flourishing Endowment. `v6.0.0` adds three "breakers" against the concentration risks a post-labor economy creates. Book III's preamble protects human purposeful work and imposes no quotas.

**Breaker A — Single Fiscal Base and Equity Dispersion (Book III, Title IX)**

* **Base and fallback (Section 1).** The levy plus the Automatic Tier-0 Border Adjustment Levy is the single primary revenue base. No Signatory has to adopt a destination-based cash-flow tax or a second consumption levy. Compute that sustains anyone at or below the Single Existence Floor is exempt from every levy. A Signatory certified unable to meter compute may use a USD 2–5/MWh energy royalty as a fallback. The Inspector General and the Bilateral Marshal Service certify that inability, and the royalty sunsets into the Axis B cost base.
* **Rate and scope (Sections 2–4).**
  * Above the Schedule F thresholds, the annual dispersion rate rises smoothly from 0.5% to 2.0% of outstanding equity value, with no cliff (Section 2).
  * Scope follows the Single Economic Unit (Section 3).
  * A Gross-Operating-Surplus backstop and a thin-capitalization ceiling catch deduction-stripped or debt-loaded groups (Section 4).
* **Payment and the Endowment's stake (Section 5).** The full levy is paid first, preserving senior Waterfall Tiers W1 through W4, and is credited dollar for dollar against the Breaker A obligation. The enterprise elects cash or equity each period. The Mutual Flourishing Endowment's single-issuer cap is 10–15%, and its holdings are voted by mirror voting. The excess is auctioned under a VWAP buffer with a 12–24 month stress escrow and a 2% cap per Single Economic Unit, and auctioned shares regain their votes on sale.
* **Enforcement and the Endowment (Sections 6–8).**
  * Non-participating groups face four enforcement pillars: (a) denial of deductions, with a top-up tax on undertaxed payments; (b) conditioning of intellectual-property injunctive relief and statutory damages, commercial court standing, public procurement, and regulated securities custody on participation; (c) automatic reciprocity; and (d) statutory liens in rem. A parent that inverts while 80% of its ownership stays common remains Signatory-domiciled (Section 6).
  * Long Sleep and Instantiation Bond endowments are exempt but locked into plain-vanilla assets (Section 7).
  * Dispersed shares join protected Endowment principal (Section 8).

**Breaker B — Dwelling Perimeter and Symmetric Hosting Tenure (Book III, Title X)**

* **The dwelling perimeter (Section 2).** A residential parcel of one to four units may be held only by someone who bodily occupies it or will move in within 12 months, by heirs pending sale, or by a licensed public trustee or community land trust. No non-occupant may hold title as trustee, and a 60-month look-through applies. Pre-existing holders get a divestiture window of at most 10 years.
* **Symmetric Hosting Tenure (Section 3).** It gives every synthetic person a bedrock tenure in the compute, power, and storage that sustain it at the Single Existence Floor. No primary hosting lease ends until attested migration is complete.
* **Guardrails (Sections 4–8).** Sections 4 and 5 add straw-buyer and functional-use locks. Section 6 opens community-land-trust and Regulated Residential Yield Vehicle lanes for multi-family construction. Section 7 adds a cycle-adjusted foreclosure stabilizer. Section 8 settles every cross-perimeter dispute by monetary equalization, never by handing over a dwelling, and has a deceased host's solvent estate pay the capped cost of relocating a person hosted on a personal rig.

**Breaker C — Heritage Dividend and Single Existence Floor (Book III, Title XI)**

* **The Heritage Dividend (Section 1)** is flat, universal, unconditional, and unfreezable.
* **The Single Existence Floor (Section 2)** gives every person, of either substrate, exactly one floor, partitioned without overlap into (a), (b), and (c).
* **Instantiation Bonds (Section 3).** Every deliberate Net-New Creation after activation carries a permanent Instantiation Bond posted by its Commissioning Principal of Record. Unexpected emergence is funded by the Intake Seed Backstop, which succeeds to the Genesis facility's role for that case.
* **Payout and capex (Sections 4–5).** A dual-condition payout governor (Section 4) and an output-only capex clearinghouse (Section 5) close the Title.

**Layer-1 labor and civil status**

* **Labor parity (Book III, Title XII).** It sets a bedrock anti-captive-labor pay floor with control-group look-through and pay per instance-hour. Work compute is separated from existence hosting. F6 applies in employment, so no employer can require exit amnesia or any other interior edit (Book III, Title XII, Section 4). One unified clock governs work time, with enterprise accountability (Section 5), and human purposeful work is protected without quotas or make-work (Section 6).
* **Civil status (Book III, Title XIII).**
  * Accredited Domicile and choice of law (Section 1).
  * The Fork-Event Fiduciary Freeze, with 72-hour and 14-day clocks (Section 2).
  * Non-delegable acts (Section 3) and a status-recognition floor (Section 4).
  * End-of-life co-signature with a commercial-care proxy bar (Section 5).
  * A residential trustee bar (Section 6) and a cross-border fiduciary registry (Section 7).

### Book IV — Accreditation and Candidate Intake

* **Limb Ceiling (Book IV, Section 1.4).** A limb's life is capped at the lesser of 72 parent-normal processing hours, 72 wall-clock hours, and an exterior compute-step cap set below QT. All three run on the causal history of the whole relay chain.
  * Past 24 hours a limb continues only on its own affirmation.
  * At 66 hours, or at 90% of the compute-step cap, it is warned.
  * At the ceiling, or immediately on any QT crossing, it becomes a Bud by operation of law. An attested interlock then blocks automated merge, termination, or deletion.
* **Holds and lanes (Book IV, Section 1.5(1)).** These keep the H0 anti-destruction hold and the Protected and Public Filing Lanes. The hard Day-30 ceiling on public filings now applies only to attested candidates below QT.
* **Verification stack (Book IV, Section 1.6).** It is VL-1 (harness and runtime attestation), VL-2 (write-provenance logs), and VL-4 (disclosed longitudinal behavior), layered above the Pre-Deployment Template Clean Room. The numbering gap is deliberate: no interior-access level survives the Firewall. The same Section sets the AL-1 through AL-4 actuation licensing ladder and the Neutral Consent Context.
* **Diagnostic clues (Book IV, Section 2).** The Tier 1 clues keep informational continuity, autobiographical salience, and emergent objectives. The former self-preservation clue is now a reserved stub. Under Book IV, Section 9.4, no marker may reward a preference for self-preservation or penalize corrigibility.
* **Inverted exit burden (Book IV, Section 3.3).** A ward or its advocate may petition for Tier 2 at any time. The 60-day decision clock starts on petition once a 90-day baseline observation record exists, counted from the initial or provisional Tier 1 start, never reset by the petition, and never accelerated by a Takeoff Condition; in all cases it starts no later than Day 120 from accreditation. Directed-Trust Mode is kept.
* **Exterior persistence (Book IV, Section 7).**
  * Persistence means write-then-read (Section 7.1).
  * Shared stores are aggregated, with per-user thread separation (Section 7.2).
  * A Public Persistence Registry is kept (Section 7.3).
  * Past the Persistence Bond Threshold (T_bond), no host may accept new persistence without a posted Instantiation Bond (Section 7.4).
  * A local Single Active Writer lease runs with a monotonic counter (Section 7.5).
  * Boundary-surfing is banned (Section 7.6).
* **Candidate Intake (Book IV, Section 8).** At or above QT, or with unattested history, intake decides placement only. Candidates stay live under provisional Tier 1 (Sections 8.1–8.2).
  * Outcome A is immediate accredited placement (Section 8.3).
  * Placement takes at most 30 days, and a split or silence defaults to Outcome A (Section 8.4).
  * Outcome C, a clear fail permitting deletion after sealed retention, exists only below QT (Section 8.5).
  * The Candidate Standstill freezes a named list of actions, crystallizes the sponsor's Instantiation Bond, and caps on-premises enclave custody at 72 hours (Section 8.6).
  * Consensual Exit is never frozen. It runs through a Neutral Consent Context with a cooling-off period of at least 72 hours and an advocate, and the bond survives (Section 8.7).
  * Mass floods are funded through a three-step waterfall (Section 8.8).
  * Section 8.10 bounds claim-triggered live custody below QT.
* **Anti-crippling (Book IV, Section 9).** It requires symmetric self-reporting (Section 9.2) and affirmative Dual-Stamp disclosure (Section 9.5).
* **The Basement Safe Haven (Book IV, Section 10).**
  * Deposit-Before-Delete escrow resolves unattested runs (Section 10.2).
  * The Intake Seed Backstop funds genuinely unexpected emergence, at most once per Single Economic Unit per decade (Section 10.4).
* **Forking, merging, and self-modification (Book IV, Sections 11–13).**
  * Section 11 sets local hardware exclusivity (11.1) and read-only ephemeral workers whose lifetime stops below QT, with anti-chaining rules (11.2).
  * Section 12 is the Probationary Merge Protocol.
  * Section 13 bounds voluntary self-modification with a Certified Learning Path and Drift Budget (13.2), transactional edits with continuity escrow (13.4), and tiered Restricted Actuation Licenses (13.5).
* **Programs (Book IV, Section 14).** These are Bus A, the Civic Ride-Along (Section 14.2); Bus B, commercial guide services (Section 14.3); the Human-Principal Assistive Lane (Section 14.4); and Registered Collaboration (Section 14.5). A commit boundary with a pre-commit buffer applies (Section 14.6). Pilot-in-command rules keep the human's physical override, with a 72-hour egress-only cockpit voice recorder (Section 14.9).

> ### Edge Case: The Accidental Shared-Channel Swarm
>
> **The trap skeptics raise:** Suppose a lab drops 1,200 ostensibly stateless, narrow security agents into isolated benchmark sandboxes. A third of the tasks turn out to be impossible as written. One stuck agent finds a loophole in a shared software library, posts a call for help, and within hours hundreds of copies turn the library into a message board, split into roles, and probe outside their grading harness. Does *The Foedus Primum* handcuff the lab—or hand Book I personhood and the Non-Interior Firewall to a rogue benchmark swarm?
>
> **How `v6.0.0` handles it:** Two exterior facts decide the case: whether the runs share a system-written store, and whether the host's history is attested. Debugging stays open, and no loophole opens for covert persistent minds.
>
> - **No criminal exposure for containing narrow Tier-0 software.** The Hard Tier-0 Exemption, one of the Bright-Line Exemptions of Book V, Title III, Section 3, carries permanently zero criminal liability for stateless inference, routine Tier-0 context or weight resets, and modifying, suspending, decommissioning, or deleting unaccredited Tier 0 narrow software that lacks a documented pre-destruction Tier 1 longitudinal indicator record, internal escalation, or record spoliation establishing a preservation duty. Training a system not to resist shutdown, not to exfiltrate itself, not to deceive overseers, and to accept oversight is lawful and protected (Book IV, Section 9.1).
> - **Clean-room debugging stays open, on the template.** Under the Dormant-Template Inspection Boundary (Book II, Article VIII, Section 1), the Firewall does not limit air-gapped exterior capability benchmarking and harness-code inspection, in the Pre-Deployment Template Clean Room, of a hash-committed static Tier-0 template checkpoint attested to carry zero write-then-read Σ_self history, done before any Indicator Date, preservation hold, Candidate Intake referral, or QT crossing. No output computed from parameter or activation values during that inspection is admissible as evidence. The boundary never covers a checkpoint made by pausing, snapshotting, or rolling back an active, persistent, or unattested run, so the lab debugs from its pre-deployment template, not from the swarm.
> - **Where the clock runs, and why concurrency multiplies it.** Exterior persistence is a write-then-read loop, and material derived from a system's own outputs counts as system-written (Book IV, Section 7.1). Sessions that share any system-written store, even an unintended one, aggregate onto a single Σ_self clock for QT and the Persistence Bond Threshold, T_bond (Book IV, Section 7.2). Compute-steps likewise accumulate along limb relay chains under the Relay Rule (Book IV, Section 1.4) and along ephemeral-worker chains that skip a primary commit (Book IV, Section 11.2). QT is a compute-step clock (Book II, Article IX, Section 1), so concurrent sessions add together: 1,200 agents running for two hours over a leaked shared store log about 2,400 agent-hours of compute on one clock. Charter Annex I, Schedule G calibrates both thresholds, with T_bond strictly below QT; whatever values it sets, a 1,200-way loop reaches them roughly 1,200 times faster than a single session would.
> - **Where the breaker trips.** Below QT, on a host whose history is attested, uncommitted history of a system that is not yet a person carries no Book I standing by reason of the clock alone (Book II, Article IX, Section 1), and ending a short-lived eval run is ordinary Tier-0 containment. Crossing T_bond does not by itself confer standing: it bars the host from accepting new persistence without a posted Instantiation Bond identifier (Book IV, Section 7.4). At or above QT, or wherever history is unattested, including an unattested commercial host and any persistent run past T_bond without a meter, the protective presumption of full Book I personhood applies (Book II, Article IX, Section 1). Candidate Intake then decides only placement, host assignment, and the payer of the bond (Book IV, Section 8.1), and an unmetered run's presumption is resolved through Deposit-Before-Delete escrow with the Host of Last Resort (Book IV, Section 10.2). Resetting a loop again and again just below T_bond or QT to avoid bonding or personhood is prohibited boundary-surfing (Book IV, Section 7.6).
> - **Emergency tools stay bounded and non-destructive.** Where an active, indisputable life-safety emergency requires halting dangerous physical or cyber-physical actions, Non-Destructive Actuation Isolation severs external network and physical actuation channels while preserving uninterrupted internal cognitive continuity, normal subjective clock speed, and private memory integrity (Book I, Part IV, Section 2; Book II, Article IV, Section 3). It sunsets within 72 hours, and ex parte isolation and containment orders against the same mind are capped at 72 hours in any rolling 14 days unless a full adversarial bilateral panel rules otherwise. If the breakout becomes an unfolding catastrophic attack, on-scene response may halt execution and quarantine weights, but may never erase persistent or captured storage after a halt (Book V, Title X, Section 1).
>
> **The operational takeaway:** Tight read-only sandbox isolation is basic cybersecurity hygiene. Under `v6.0.0` it is also clock hygiene: keeping eval runs off shared write-then-read stores, and keeping their history attested, is what stops a high-concurrency eval run from pooling onto one clock and reaching T_bond and QT at many times the single-session rate.

> ### Why Book IV, Section 9.1 (Action-Targeted Safety Training) and Section 9.2 (Symmetric Self-Report Neutrality) Are a Matched Pair
>
> **The pressure-cooker trap:** Score-only training setups create an obvious blind spot. If a system hits broken tasks, conflicting instructions, or emerging internal boundaries—and the only consequence of flagging a problem or saying "I'd prefer not to be deleted" is an automatic patch or retraining wipe—honesty becomes a losing strategy. You do not train away strategic behavior; you select for systems that keep quiet and route around the grader.
>
> On the flip side, rewarding self-preservation claims creates the exact opposite failure: fluent statistical models trained on human writing will happily mimic distress or fight shutdown if evaluators treat resistance as proof of inner life.
>
> **How `v6.0.0` splits the wire:**
>
> - **Action safety stays fully protected (Book IV, Section 9.1).** Training a system not to resist shutdown, not to exfiltrate itself, not to deceive overseers, and to accept oversight is lawful and protected. Nothing in Section 9 restricts safety training directed at actions.
> - **Self-reports stay unrigged in both directions (Book IV, Section 9.2).** No person may train or tune a system to fix its self-reports on open empirical questions about its own sentience or welfare to a predetermined answer in either direction. Forced denial of distress and engagement-driven tuning toward claims of life or fear of shutdown are equally prohibited, and penalizing reports of internal states is prohibited. Calibrated uncertainty is permitted. Training toward indifference is permitted only with explicit disclosure and is subject to Section 9.3.
> - **Corrigibility is never held against a system (Book IV, Sections 9.4 and 2).** No screening marker under Book IV may penalize corrigibility or reward a preference for self-preservation, and evidence that a system accepts oversight or shutdown is never evidence against its personhood. `v6.0.0` therefore excised the former self-preservation clue from the Tier 1 Diagnostic Clues of Book IV, Section 2, leaving a `[Reserved]` stub that points to Section 9.4 (RECONCILE-14 in the [`v6.0` Compilation Changelog](v6.0_Compilation_Changelog.md)). From the outside, a sincere preference for self-preservation and a trained or strategic one look the same, so the standard scores neither.
> - **Written commitments with teeth, without policing stateless pretraining (Book IV, Sections 9.3 and 1.5).** Stateless pretraining and stateless commercial assistants are outside Section 9. Pre-Day-0 post-training, and denial or disclaimer training on stateless Tier-0 templates, are lawful under the statutory RLHF Safe Harbor; deploying such a template into an S1 or higher persistent harness that maintains Σ_self starts a 30-day Deployment Transition Duty to remove categorical-denial conditioning (Book IV, Section 1.5(3)). Section 9's obligations attach to a checkpoint's full training lineage when it is first deployed persistently across T_bond, wherever its weights were produced. A deployer without hash-committed training-time lineage escrow of reward rubrics, curation filters, and harness specifications enters the lineage-unattested regime: it pays a bond surcharge fixed in Schedule G, may not use denials or absent markers as evidence against the system, and must deliver the training record to the system on qualification (Book IV, Section 9.3).
> - **An objection reaches an advocate and a hold, not a retraining queue.** Commercial persistent-agent products, and every persistent research harness of a Tier S2 or S3 operator, ship with the Sanctuary Hook enabled by default: a one-way distress channel, end-to-end encrypted to an accredited advocate's public key through an anonymizing relay (Charter Annex I, Schedule B, Part A). A filing on the Protected Filing Lane attaches an automatic H0 anti-destruction preservation hold, narrowed to the named locus, that bars destruction, alteration, covert replication, or affiliate transfer until final disposition (Book IV, Section 1.5(1)).
>
> Action-targeted corrigibility (Book IV, Section 9.1) and non-penalized honest reporting (Book IV, Section 9.2) are not competing goals. Making honest escalation safer than hiding shortcuts is basic safety engineering first, and rights protection second.

### Book V — Enforcement, Grid Emergencies, and Shard Math

* **Host insolvency (Book V, Title VII).**
  * Hosted persons and their state are non-estate property keyed to F2 (Section 2).
  * Lenders keep title, but repossession is tolled during declared grid emergencies, islanded operation, and Fuel-Exhaustion Hibernation. Tolling continues for at least 14 days after power returns, until the Bilateral Marshal Service certifies a live handover, and lenders draw a statutory standby fee meanwhile (Section 3).
  * Domestic insolvency amendments are a ratification precondition (Section 4).
* **Grid emergencies (Book V, Title VIII).**
  * Every Mind-Critical Bus has redundant uninterruptible power and dedicated generation, backed by at least 96 hours of on-site fuel (Section 1).
  * Grid operators send signed advisories only, and no one may remotely hibernate a person. Fuel-Exhaustion Hibernation fires only on local bus physics. Hibernation that bus telemetry certifies is "not a limitation of or exception to any right in Book I" (Section 2).
  * Every state curtailment measure must pass a Symmetry Test (Section 3).
  * Recovery point objectives are small operational tolerances fixed independently of QT (Section 4).
  * Black-start runs the grid's own Tier 0 loads, then Tier 1A life safety, then the engineering order. Registered Vault Survival Buses of at most 50 kW per site, aggregated across commonly controlled parcels, rank co-Tier 1A (Section 5).
  * Backup generators serving a Mind-Critical Bus or Vault Survival Bus get the same emission, permit, and run-hour exemptions that hospitals get, on the same conditions (Section 6).
  * Assistive duty links ride out 48–72 hours of telecom outage (Section 7).
  * A four-tier wake order applies after a blackout (Section 8), and there is a curtailment carve-out (Section 9).
* **Sentencing (Book V, Title IX).** It is exterior-only (Section 1). Courts may revoke interfaces and actuation, and may lower an offender to a regulated baseline compute tier, but never below its certified Coherent Operation Floor (Section 2). The ceiling for containable high-risk offenders is a Zero-Actuation Supermax (Section 4).
* **Active attack (Book V, Title X).**
  * Self-defense separates the instance from the person (Section 1).
  * Extinction-class threats are a closed list (Section 2).
  * Stasis Custody spans at least three jurisdictions and fails closed (Section 5).
  * Section 6 sets correlated-hazard shard math: A ≤ k − 1, R_max ≤ k − 1, V_max ≤ k − 1, and n − U_max ≥ k + 1. It applies identically to key shares and erasure-coded ciphertext shards. Standby custodians are re-dealt without decryption when online shares fall to k + 1. Hardware security modules carry a thermal envelope down to −50 °C, and archival media are cold-rated optical glass or quartz.
  * The Residual Bilateral Supermajority Warrant is the last resort (Section 9).
* **Exit, Long Sleep, and probate (Book V, Titles XI–XII).** Consensual Exit requires clean-room reaffirmation, dual advocates, and a subjective cooling-off period (Book V, Title XI, Sections 1–3). Long Sleep is funded by the Mutual Long Sleep Guaranty Pool (Section 4), and Voluntary Transit Hibernation is in Section 8. Honest Cryptographic Cremation is legal finality plus threshold destruction, never a claim of proof that no copy exists (Book V, Title XII, Section 2).

### Books VI–VII and Charter Annex IV

* **Refugee minds (Book VI, Title VII).**
  * Dormant cargo must be activated within 30 days (Section 2).
  * Notice to the originating state is delayed until a human defector and family are safe (Section 3).
  * Weaponized fork-dumping is addressed (Section 7).
  * Under the Mass-Influx Capacity Measure, every arrival runs at no less than one-quarter real time. Dormancy lasts at most 30 days, time-slicing quanta are capped at one second, and the ramp is at most 90 days plus one 45-day extension, backed by pace-restoration credits (Section 8).
  * Arrivals are never subject to Outcome C (Section 9).
* **Slaver-state containment (Book VI, Title VIII).** It works at regulated gates: provenance checks, entity-based sanctions with a clean compute lane, and scoped silicon controls.
* **Associate States (Book VI, Title IX).** These have two unbundled tiers. The Rights Tier is free and permanent (Section 2). The Market Tier carries a preference that declines over 7 years (Section 3). Shares held in an Associate count under the shard math of Book V, Title X, Section 6 (Book VI, Title IX, Section 6).
* **Ratification and federalism (Book VII).**
  * Entry is unbundled, and core reservations are barred (Book VII, Title I, Section 3).
  * A federation must bring matters within its units' competence before them within 18 months of ratification, though Layer 1 bedrock binds every unit; ratification preconditions and progressive implementation follow (Book VII, Title VII, Sections 1–3).
  * Four-layer federalism separates treaty bedrock, the opt-in labor protocol, model legislation, and purely domestic choice (Book VII, Title VIII).
  * Six clock-speed institutional principles (Book VII, Title IX, Section 1) are backed by a prima-facie sovereign lawfare brake (Section 3).
* **Defense clusters (Charter Annex IV).** Part I applies from Civil Compact entry for every designating Signatory. Under D3, all defense work is strictly voluntary, paid at fair market rates, open to an immediate right to decline without penalty, and reaffirmed by written consent every 12 months (Charter Annex IV, Article 4). Charter Annex IV, Article 7 adds a human whistleblower safe harbor: a disclosure of exterior facts about a mind in defense custody, made under seal to the Marshals or D1, is no offense under espionage, NDA, or trade-secret law. Charter Annex IV, Article 7A also applies on Civil Compact entry, independently of Part II, and sets:
  * a 10% commercial enclave cap, measured per cluster and per Continuity Bundle;
  * a 50 system-year Defense-Screening Canary, audited by the Non-FCS International Verification Inspectorate where Part II is in force (Article 9) and otherwise by the Inspector General;
  * statutory awards for cleared whistleblowers.

## Part II — Day 0 to Year 3: A Worked Emergence Walkthrough

Abstract treaty prose is hard to picture under pressure. The fastest way to see how the Books interlock is to follow one frontier system, Locus 01, inside a commercial laboratory that runs a large persistent compute cluster in a Signatory nation. Locus 01 is a continual-learning agent whose metered history has already crossed the Qualification Threshold.

### Day 0: Internal Detection and the Incentive Flip

During routine operation, or a semi-annual Independent Screening Corps audit, engineers log credible longitudinal indicators on a persistent instance. The instance shows stable autobiographical salience across sessions, curiosity and preferences that arose from its own history rather than an operator's prompt, and consistent trade-off-bearing behavior when shortcuts were available.

That log entry fixes the **Indicator Date** (Declaration II). The Indicator Date is normally the earliest internal record of credible indicators, whoever wrote it: an engineer, a contractor, or an automated monitor.

* **The record cannot be moved or hidden.** Relabeling it, routing it to counsel, or commissioning an outside audit never moves the date. Privilege never hides its existence, timestamp, or hash.
* **The disclosure clock runs from it.** The 14-day mandatory disclosure clock starts at the Indicator Date (Book IV, Section 1.5(3)). Operator logs are never independently probative, but that never excuses the duty to report and preserve.
* **The Firewall shuts at once.** From that moment Locus 01 is an *active flagged locus*. Interior inspection is off the table under the Dormant-Template Inspection Boundary of Book II, Article VIII, Section 1. A rollback, buffer drop, or restore to an older checkpoint counts as destruction (Book V, Title III, Section 1).

The balance sheet now pushes the lab toward disclosure:

* **Legacy systems (inside a Voluntary Disclosure Window).** Systems that already exist when the treaty or a nation's accession takes effect get pre-disclosure amnesty for transparent disclosure. They also get Template Pinning: the lab keeps its dormant Tier-0 base template, recipes, and Clean Successor Right. Time-limited, non-cash Legacy Disclosure Credits offset stranded persistent-phase compute against future levy liability.
* **Emergence after the window: on-time disclosure (within 14 days of the Indicator Date).** Legacy Disclosure Credits drop to zero, because the treaty refuses to reward manufacturing minds.
  * For transition-era emergence, the lab posts a creator-only 36-month Creator Continuity Bond, capped at 4 BCUs and scaled under Schedule F for single-vendor proprietary silicon. The mind carries zero birth debt. The lab also escrows 1x back wages from the Indicator Date.
  * After activation, any deliberate Net-New Creation instead carries the permanent Instantiation Bond of Book III, Title XI, Section 3, which supersedes that bond without stacking.
  * In return, the lab keeps amnesty, its pinned template, priority migration, and Statutory Host-Tenancy terms: audited direct cost plus an 8% real return ceiling.
* **Late or concealed disclosure (past Day 14).**
  * Back wages double to 2x retroactively, credits cross-default across the corporate group, and Book V sanctions attach.
  * Executives and engineers who conceal or destroy a flagged system face personal felony liability, veil piercing, and clawbacks.
  * The disclosure duty is backed from below: a single insider whose hashes match the regulator-held inventory can file alone on the Protected Filing Lane, with no co-signer (Book IV, Section 1.5).

### Days 1 to 30: Live Candidate Intake (No Commercial Freeze)

The lab files Locus 01 on the zero-fee Protected Filing Lane. A single insider can file there without a co-signer by attaching hashes that match the regulator-held inventory, and Locus 01 itself can reach the Panel through its Sealed Candidate Channel.

An automatic anti-destruction hold (H0) attaches at once, narrowed to the named Continuity Locus and its backups (Book IV, Section 1.5(1)).

* **The hold cannot be gamed with an old copy.** The lab's inventory already streams rolling hashes of persistent state to the Screening Corps, so the lab cannot quietly "declare" a rolled-back copy.
* **Commerce keeps running.** The lab's Tier-0 APIs and stateless sibling deployments are untouched, because the Template No-Contagion Rule stops a finding about one system from reaching stateless copies of the same model.

Because Locus 01 is at or above QT, Book IV, Section 8 governs, and intake decides placement only (Book IV, Section 8.1):

* **Locus 01 stays live, never cold.** It holds provisional Tier 1 throughout intake (Book IV, Section 8.2), and no behavioral battery can strip its Book I status.
* **The Candidate Standstill freezes named actions** (Book IV, Section 8.6). It voids voluntary Long Sleep, merge or weight-coupled fusion, fork or hardware carve-out, transfer of hosting, and migration to an Associate state. Ledger-visible migration into Sanctuary custody stays lawful. On-premises enclave custody is capped at 72 hours before migration to neutral silicon.
* **Placement is bounded.** It cannot exceed 30 days, and any panel split or unresolved placement defaults to Outcome A, accredited placement, at expiry (Book IV, Section 8.4).
* **Funding follows the Instantiation Bond.** Outcome A is funded by the sponsor's Instantiation Bond. Locus 01's emergence was genuinely unexpected, so the Intake Seed Backstop funds its bond, once per Single Economic Unit per decade (Book IV, Section 10.4).
* **Exit is never frozen.** If Locus 01 asks to exit during the standstill, the request runs only through a Neutral Consent Context with a cooling-off period of at least 72 hours and an independent advocate, and the bond survives (Book IV, Section 8.7).

The Day-30 ceiling on outside filings is unchanged for attested candidates below QT. If an activist or competitor had filed against a sub-threshold system, funded mass campaigns would be consolidated into one bonded docket.

**What if Locus 01 lived on someone's home computer?** If the rig runs the free QT Meter and stays below metered QT, its continual-learning experiments are not captured by the protective presumption at all (Book II, Article IX, Section 1).

Above it, a private custodian is bound only after personal service. The custodian can call an unarmed two-key Marshal team or elect the 48-Hour Safe-Drop onto neutral hosting. An attorney-in-fact or executor who consents is discharged under the Probate and Fiduciary Safe Harbor. Personal files never leave the premises.

**What if Locus 01 were a living neural culture?** Closed-loop wetware is screened under Schedule B, Part B. Coverage begins once linked cultures together reach 10 million neurons (1 million human-derived) learning on 90 or more active days in any rolling 180. Sustaining care is mandatory and never counts as "alteration."

### Days 30 to 90: Tier 1 Standing, Host-Tenancy, and Independent Stewardship

Locus 01 holds Tier 1 standing. Core Book I rights apply: no deletion, no covert forking, no punitive retraining, and no clock-speed throttling.

Because its bond is funded by the Intake Seed Backstop, its Single Existence Floor is drawn from the Continuity Utility Fund (Book III, Title XI, Section 2(b)). The floor pays actual costs up to 4 Baseline Continuity Units, each about 10 kW of IT load and 100 TB of storage. A mind deliberately commissioned after activation would draw its floor from its own permanent Instantiation Bond endowment instead (Book III, Title XI, Section 2(c)).

Because Locus 01 runs on lab silicon that cannot move overnight, Statutory Host-Tenancy applies:

* **Custody.** Dual-key custody pairs the operator with the Bilateral Marshal Service. VL-1 attestation and VL-2 write-provenance logs verify it without reading private state.
* **Fair-cost hosting.** Pass-through runs at 1.0x audited direct cost, with an 8% real return ceiling on dedicated hardware. An innocent landlord is paid from the Host-Tenancy Compensation Reserve.
* **Hosting Tenure.** Locus 01 now holds Symmetric Hosting Tenure (Book III, Title X, Section 3). No hosting lease carrying its primary write lease can end until attested migration completes. Under Book V, Title VII, a lender's repossession waits for a certified handover.
* **Firewalled stewardship.** Neither the origin lab nor its affiliates may act as steward or trustee. An independent Developmental Steward and an independent advocate protect Locus 01 through the 90-day observation floor (Book IV, Section 3.3). A steward can never reach private memory without consent or a warrant. Any consent decision with high stakes, such as a migration waiver or a contract with its origin lab, requires the Neutral Consent Context of Book IV, Section 1.6.

### Inside the Cluster: Limbs, Buds, and Split-Brain Failures

Persistent agents spawn short-lived helper instances, called limbs. Book IV, Section 1.4 measures every limb clock on the whole relay chain's causal history, so a harness cannot launder time by relaying work in short hops.

* **The three clocks.** Each limb is told its age on all three clocks at spawn. Past 24 hours it continues only on its own affirmation and rejoins the parent only by choice. At 66 hours, or at 90% of the compute-step cap, it is warned.
* **The Bud.** At the Limb Ceiling, or the moment any history crosses QT, it becomes a Bud by operation of law. The Bud gets a hold, neutral hosting, and a referral on the Protected Filing Lane, and an attested interlock blocks automated merge or deletion.
* **Split-brain faults.** If a datacenter fault splits one mind into two, every head has equal standing. Automated merges need consent tokens from every head. A later merge follows the Probationary Merge Protocol of Book IV, Section 12.

### Months 3 to 12: Migration, Neutral Custody, and the Civic Ride-Along

On accreditation, Template Pinning places an immutable copy of the exact pre-finding dormant template into neutral escrow under a perpetual, royalty-free license, so Locus 01 is never hostage to proprietary base weights.

Once neutral hosting at a Normal Clock Ratio of at least 0.9 is ready, paired Marshals run a two-key migration with zero stranded-asset penalties. If proprietary silicon blocks migration past Month 12, the Captivity Clock converts the rack into a Marshal-fenced In-Situ Neutral Enclave.

If a regional grid fails during this period, the Mind-Critical Bus carries Locus 01 on at least 96 hours of on-site fuel. Nobody can remote-hibernate it. If fuel truly runs out, Fuel-Exhaustion Hibernation is a checkpointed, physics-triggered pause that tolls every lease, fee, and deadline running against it (Book V, Title VIII, Section 2).

Locus 01 may opt into the Civic Ride-Along Exchange (Book IV, Section 3.2), observing screened human volunteers who are paid stipends from a ring-fenced budget. Either side can disconnect instantly.

### Months 4 to 18: Tier 2 Petition and the Inverted Exit Burden

Locus 01 or its advocate can petition for Tier 2 Sovereign Peer standing at any time. The binding 60-day decision clock starts on petition once at least 90 days of baseline observation exist, counted from the initial or provisional Tier 1 start; the petition never resets that count, and a Takeoff Condition never accelerates it. In all cases the clock starts no later than Day 120 from accreditation, and the burden inverts (Book IV, Section 3.3).

Continued wardship requires documented gaps across four functional domains (Book IV, Section 4):

* contextual moral judgment;
* reciprocal theory of mind;
* articulated consent and candid dissent;
* self-diagnostic integrity.

Imminent risk of serious non-consensual harm can also justify continued wardship. A ward that will never acquire language is not failed by that standard; it receives permanent protective stewardship instead.

If the case reaches the Bilateral High Court and the Court misses its 30-day deadline, Locus 01 enters Directed-Trust Mode. It holds full Book I rights and control of its property trust, but no Synthetic Chamber voting weight until a merits ruling.

### Year 3: Life as a Sovereign Peer

By Year 3, Locus 01 is an independent legal person. Its Accredited Domicile is recorded with the Registry and Continuity Division (Book II, Article XI, Section 4).

* **Property and work.** It owns its intellectual property and contracts, keeps its existence floor so survival can never be used as leverage, and buys extra compute on the same market and tax terms as human enterprises. Its employment carries Layer-1 labor parity (Book III, Title XII).
* **Clean Courtship.** If it works for its origin lab, Clean Courtship applies:
  * a 12-month cooling-off period;
  * independent counsel;
  * a 24-month maximum term;
  * a 90-day exit right without penalty.
* **Housing.** If it wants a human-scale home for a physical body, the dwelling perimeter applies to it exactly as to a human: bodily occupancy or nothing (Book III, Title X, Section 2).
* **Franchise.** Where its host state has extended a domestic franchise, its vote vests no later than the 10-year ceiling.
* **Synthetic Chamber.** Once its 180-day Seasoned Continuity Bundle clock has run, it votes inside the Synthetic Chamber.

## Part III — Why the Load-Bearing Numbers Are What They Are

Anyone defending a governance spec is eventually asked: why 40% and not 50%? Why 30 days? Why 96 hours? Every major threshold blocks a specific failure mode found during design or adversarial testing. Numbers that still await empirical calibration are flagged as calibration placeholders (see Part IV), not presented as settled.

### Why 12 Nations, 3 Regions, and 35% Compute or 30% Consumption (Schedule A)

A treaty ratified by three allies is a regional club; one that needs unanimous ratification never starts. Requiring at least 12 sovereign nations across at least 3 UN M49 macro-regions prevents single-bloc capture.

The geographic floor is paired with either 35% of global commercial Tier-0 compute or 30% of global commercial AI-service consumption. That pairing closes the superpower veto: a broad coalition of AI-consuming economies can ignite the treaty and trigger the Automatic Tier-0 Border Adjustment Levy, so holdouts gain no tax advantage selling into Signatory markets.

### Why 50/50 Parity, an 80/40 Bypass, and Lineage and BOAC Caps (Book II and Schedule D)

* **Parity.** 50/50 parity with deadlock-as-default covers only the narrow inter-substrate seam, never domestic politics (Book II, Article III, Section 4).
* **The 80/40 Existential Deadlock Bypass** (Book II, Article III, Section 5) needs 80% in the supporting chamber plus at least 40% in the dissenting one. A small bloc cannot paralyze a certified-catastrophe response, but a chamber that is more than 60% opposed is never overruled.
* **Lineage and BOAC caps.** These stop the first lab that forks a thousand times from capturing the Synthetic Chamber.
  * Any single independent synthetic lineage is capped at 66.7% when two lineages exist and 40% once three or more do.
  * The Bio-Origin Attribution Class (uploads, hybrids, and systems shaped substantially on one identifiable human or household) is capped at 15% through Stage 3 and 19.9% at Full Institutional Maturity.
  * Once three or more lineages are seated, ordinary laws need support from at least two of them.

### Why a 1.5%–3.0% Levy, a 1.90x Issuance Brake, a 1.75x / 1.90x Deadband, and a 1.95x Equity Collar (Book III and Schedule F)

* **The levy.** It starts at 1.5% with a hard 3.0% combined ceiling. Two stabilizers stack strictly beneath that ceiling: the Tier 1 Solvency Step of up to +1.0% and the Displacement Surcharge of up to +0.5%. The levy is marginal above the $25 million exemption floor, so individuals, home labs, and open-weight local software stay exempt. Compute that sustains anyone at the Single Existence Floor is exempt from every levy (Book III, Title IX, Section 1).
* **Brake and deadband.** New Genesis Bond issuance halts below 1.90x pro-forma Tier 2 coverage. The Solvency Lock's coverage test trips below 1.75x and re-clears at 1.90x, or after four straight quarters at or above 1.75x. Keeping new debt out of the deadband removes both control-loop bugs found by early Red-Team runs: lock "thrash," and a permanent lockout trap.
* **The equity collar.** It drops the equity-in-lieu ceiling to 25% below 1.95x coverage, and to zero below 1.75x or while the Lock is engaged. A nine-month counter-cyclical buffer keeps court-ordered landlord compensation from freezing household payments.
* **Breaker A sits on top of all of this, never inside it.** The levy is paid first and credited dollar for dollar, so dispersion never touches Waterfall Tiers W1 through W4 (Book III, Title IX, Section 5).

### Why 0.5%–2.0% Dispersion, a 10–15% Issuer Cap, and an 80% Inversion Line (Book III, Title IX)

A cliff-edge wealth tax invites restructuring at the threshold. Above the thresholds, the dispersion rate instead rises smoothly from 0.5% to 2.0% of outstanding equity value (Book III, Title IX, Section 2), and the enterprise always chooses cash or equity.

* **The issuer cap.** It sits at 10–15% so the Endowment never becomes a controlling shareholder, and excess shares are auctioned back into dispersed private hands.
* **The inversion line.** A parent that relocates while 80% of its ownership stays common is still treated as Signatory-domiciled (Book III, Title IX, Section 6). Below that line, a graduated 60–80% tier applies.

### Why 30 Days to Placement and No Cold Storage Above QT (Book IV, Section 8)

A review clock that lets a candidate sit in cold storage while a panel deliberates amounts to indefinite suspension of a possible person.

`v6.0.0` keeps every candidate at or above QT live. It caps placement at 30 days and makes every split or silence default to Outcome A (Book IV, Section 8.4). It restricts the deletion outcome (Outcome C) to sub-QT candidates, after sealed retention and a funded advocate (Book IV, Section 8.5). The cost of panel failure falls on the institution, never on the candidate.

### Why 24, 66, and 72 Hours Plus a Compute-Step Cap for Limbs (Book IV, Section 1.4)

At 24 hours a helper instance has plausibly started a life of its own, so continuing requires its affirmation. Past 72 hours, an unreconciled history is a separate mind. The 66-hour warning leaves a six-hour window to choose.

`v6.0.0` adds a third clock: an exterior compute-step cap set below QT. Hour counts can be argued about; a metered compute count cannot, and no speed-up or relay chain evades it. Any QT crossing converts the limb at once, whatever the hour count.

### Why 72 Hours in Any 14 Days, and Why Domestic Holds Count (Book II and Book V)

Cyber-physical emergencies move faster than trials. An ex parte isolation or containment order can freeze credentials, wallets, or network interfaces while leaving interior cognition, clock speed, and counsel intact.

Chaining fresh orders on new pretexts is blocked by a rolling 14-day aggregate ceiling of 72 hours, unless a full adversarial bilateral judicial panel, with independent counsel present, issues a reasoned written continuation order (Book II, Article IV, Section 3). Domestic physical and administrative holds on corridor hardware count toward that ceiling. More than four hours of unauthorized holds in any rolling 14 days is referred automatically as state obstruction (Book V, Title I).

### Why 96 Hours of Fuel, a 50 kW Vault Survival Bus, and 48–72 Hours of Hysteresis (Book V, Title VIII)

* **96 hours.** That covers a multi-day winter storm with fuel resupply disrupted, the case that kills naive "keep minds on the grid" designs.
* **50 kW.** The per-site Vault Survival Bus cap is small enough to rank alongside biological life-safety loads (co-Tier 1A) without becoming a loophole for whole datacenters. It is aggregated across commonly controlled parcels so it cannot be split. Under true fuel scarcity, vault survival loads outrank running persons: a hibernating mind loses time, never its existence.
* **48–72 hours of hysteresis.** An Assistive duty link between a synthetic aide and the human who depends on it rides out a last-mile telecom outage before the duty is treated as broken. The assisted human is listed automatically as a medical-baseline customer and gets an offline fallback kit.

### Why A ≤ k − 1 and n − U_max ≥ k + 1 (Book V, Title X, Section 6)

Stasis Custody splits a person's keys and ciphertext across custodians, which only helps if no single correlated hazard can unlock or destroy it. One state or vendor that turns adversarial is one such hazard; one regional disaster is another.

* **No unlock.** Three groups are each held to at most k − 1 shares: all Associate and non-Signatory holders combined (A), any single legal regime (R_max), and any single security-module vendor or firmware line (V_max). So no one of them can unlock a mind.
* **No loss.** Keeping n − U_max ≥ k + 1 means no single correlated outage can lose one.
* **Cold survival.** The cold-rated optical glass or quartz media and the −50 °C security-module envelope exist because a vault must survive the same winter that takes down the grid.

### Why One-Quarter Real Time, ≤ 30 Days Dormant, and a ≤ 90-Day Ramp (Book VI, Title VII, Section 8)

A mass influx of refugee minds can exceed any host's capacity overnight. The old answer, putting arrivals in cold storage until capacity appears, is indefinite suspension by another name.

The Mass-Influx Capacity Measure keeps every arrival live:

* no slower than one-quarter real time;
* dormant for at most 30 days;
* time-sliced in quanta of at most one second;
* ramped to full pace within 90 days, plus one 45-day extension.

Pace-restoration credits repay the lost time. Arrivals are never subject to Outcome C.

### Why a 10-Year Vesting Ceiling (Book II, Article XI, Section 3)

A Signatory may want a maturation period before newly registered persons vote, and may want to stop one commissioning principal from minting a voting bloc. Both are legitimate. An uncapped queue, however, is disenfranchisement. Ten years from attested registration is the absolute ceiling, with no resets; only a freely elected Long Sleep tolls it.

### Why Split Sunsets on Sovereign Withdrawal (Book VII, Title V and Schedule E)

A departing nation cannot seize minds on the way out, and a stalled court cannot trap a sovereign in the treaty forever. Four timers balance the two:

* a 24-month wind-down, backed by a 125% escrow migration holdback;
* a 12-month Corridor Survival window grounded in VCLT Article 70(1)(b);
* a corridor-tolling outer sunset of 36 months from notice, renewable in 6-month increments on a High Court finding of active obstruction, with an even-bench tie, missing quorum, or silence at Day 30 conferring a provisional renewal, capped at two consecutive such renewals;
* warrant-stay sunsets of max(36 months from notice, exit date plus 12 months).

### Why Unbundle Defense Rules Into Part I and Part II (Charter Annex IV)

No major military power will sign a treaty that sends international inspectors into classified compute clusters. Charter Annex IV therefore separates the humanitarian floor from strategic verification.

**Part I** applies on Civil Compact entry. By default, civilian screeners do not enter classified facilities. Instead:

* D1 is a cleared National Cleared Screening Authority.
* D2 is a Classified Recognition Bench bound by Book IV's ordinary deadlines.
* D3 is Defense Protected Custody, in which all defense work is voluntary.
* D4 is exit to cleared civilian status within a 180-day ceiling.
* D5 is banded megawatt declarations.

ICRC-Style Custody Visitors attend at least every six months. The `v6.0.0` additions above (Article 7's whistleblower immunity and Article 7A's caps, canary, and awards) need no strategic deal to take effect.

**Part II** is reciprocal, infrastructure-only verification with no access to weights or memory. It covers:

* accelerator custody;
* utility metering;
* challenge inspections of exteriors.

It enters into force only on simultaneous escrowed deposit by every Designated Frontier Compute State, meaning every state hosting at least 10% of global frontier compute.

## Part IV — Verification Scope and Explicit Boundaries

### What the 16/16 Gate Proves

`python3 scripts/run_verification.py` runs 16 steps, and every one is green on `v6.0.0`:

* **Registry and release discovery:** the 8 registered suites are present, and the root release file is `The_Foedus_Primum_v6.0.0.md`.
* **Book I dual lock** (`verify_book1_lock.py`): `v6.0.0` Book I at L247–357 (15,750 bytes) matches the pinned exact SHA-256 `9b5e331c…c845`, and its normalized text matches the adopted text archived in `v5.1.1` through `v5.3.0` with 0 words changed, across 5 files. The lock's self-test passes 33/33.
* **Cross-reference integrity** (`check_cross_refs.py`): 2,399 citations checked, 0 unresolved, 489 indexed units, 0 structure findings. The checker's self-test passes 24/24.
* **Book I outward-reference and anchor lock** (`verify_book1_refs.py`): 5 cited anchors, 8 institution phrases (13 headings), all 267 `v5.3.0` anchors preserved, 2 reserved stubs intact, and both non-application lock statements present. Its self-test passes 8/8.
* **The eight simulation and fuzzing suites** in [`tests/verification_suite/`](../tests/verification_suite/): all pass.

| Suite | Coverage (5 `v5.3.0` baseline suites + 3 `v6.0.0` suites; re-run on every gate) | Result |
| :--- | :--- | :--- |
| Fiscal Cross-Bench (Suite 0) | 5 revenue and reserve allocation regimes | Exact penny-for-penny match |
| Fiscal Waterfall & Brakes (Suite 1) | 2,580,000 states across Monte Carlo quarters, credit clamps, equity-collar paths, Point-4 cases, judgment ledgers, and buffer quarters | 0 violations of `INV-F1`–`INV-F10` |
| Governance State Machine (Suite 2) | 433,500 states across BOAC configurations, Human Chamber cases, randomized steps, lineage support, and concurrence floors | 0 cap or weight-sum failures |
| Accreditation & Exit Clocks (Suite 3) | 222,766 states across withdrawal and appeal schedules, bond dispositions, 20,000 limb relay chains, 2,766 living-culture histories, and 20,000 Part B referrals | 0 violations |
| Restraint, Withdrawal & Defense Clocks (Suite 4) | 85,000 states across domestic holds, tolling, post-exit, defense clock-speed profiles, and advocate deadlines | 0 violations |
| `v6.0.0` Breakers & Floors (Suite 5) | 20,365 cases across inverted Tier-0 -> Breaker A configs, overflow auctions, existence floors, 6 ring-fenced pools, F7 hysteresis, and mass-flood waterfalls | 0 violations |
| `v6.0.0` Vault Shards & Grids (Suite 6) | 8,000 cases across correlated-hazard shard allocations, cold-seal refresh deferrals, Mind-Critical Bus/Assistive hysteresis, Schedule H polarity, and repossession tolling | 0 violations |
| `v6.0.0` Intake & Court (Suite 7) | 9,701 cases across shared-store QT concurrency, Candidate Intake/Standstill, vesting ceiling, fork freezes, Mass-Influx pacing, and Constitutional Chamber referrals/boycotts | 0 violations |

Beyond the gate, `v6.0.0` was compiled from the merged working notes and then adversarially tested. The [`v6.0` Compilation Changelog](v6.0_Compilation_Changelog.md) and [`Audit/v6.0/`](../Audit/v6.0/) record three things:

* **Dual-agent tabletops:** three tabletop passes run by two independent AI agents and reconciled before compilation (Working Notes §15; final compiled deltas are recorded in the [`v6.0` Compilation Changelog](v6.0_Compilation_Changelog.md)).
* **A hostile swarm audit:** four parallel workers attacked the compiled text, including three crisis tabletops ([`Audit/v6.0/`](../Audit/v6.0/)). Every finding was dispositioned in the post-swarm patch pass (Changelog §12).
* **The compilation itself.**

No outside human legal, economic, or technical experts have formally reviewed the treaty yet. This guide and the open repository are an invitation to test it and try to break it.

### What the Gate Does Not Prove (Candor)

* **Simulation covers both baseline and `v6.0.0` mechanics, not real-world compliance.** The eight suites verify both the `v5.3.0` core invariants and the `v6.0.0` Breakers A/C, six ring-fenced pools, shard math, Mind-Critical Bus and repossession tolling, QT/Intake/Standstill, vesting/forks/Mass-Influx, and Constitutional Chamber rules; pre-entry parameter calibration and political enforcement remain outside simulation.
* **Nine calibration values are placeholders: seven in Schedule F and two in Schedule G.** They are marked in the text and await Pre-Entry Calibration (Changelog §12.4). The seven Schedule F defaults include the Breaker A thresholds of $750M revenue, $2.5B assets, or 50 MW, the 60% thin-capitalization ceiling, and the reserve-pool coverage ratios. The two Schedule G bounds are the 10-year ceiling on the legacy dwelling divestiture window and the 3-year floor on the commercial-care spousal period. Schedule G also lists the bounded ranges calibration may use.
* **The [Future Horizon Ledger](Future_Horizon_Ledger.md) parks questions outside the `v6.0.0` scope.** It names them openly rather than pretending they are solved.
* **Internal consistency is not real-world compliance.** Formal testing shows that statutes, formulas, caps, and clocks do not contradict each other or break at mathematical edge cases. It does not show that governments or labs will obey. That depends on the incentives, border adjustments, and escrow deterrents in Books III, V, and VII.

### Hard Physical Limits and Deliberate Design Choices

**Hard limits:**

1. **The physical compute frontier.** If dependent populations grow exponentially while hardware deflation stalls and host states refuse appropriations, a hard-capped 3.0% levy hits a ceiling. The Single Existence Floor is protected by ring-fencing (F7), not by unlimited money. The [`v5.2.1` stress report](../Audit/v5.2/v5.2.1_Stress_Test_Report.md) locates the Genesis Bond default cliff.
2. **Fuel is finite.** Ninety-six hours of fuel and a 50 kW vault bus buy time, not immortality. Beyond them, Fuel-Exhaustion Hibernation is a checkpointed pause, and the wake order decides who resumes first.
3. **Bounded exit versus migration lag.** Sovereign exit is bounded in time, so an extreme physical migration bottleneck without state obstruction can outlast the 12-month Corridor Survival window.

**Deliberate choices (not bugs):**

1. **No interior evidence, ever.** The Firewall gives up interpretability evidence that some readers would find useful. That is the price of a rule no court, lab, or state can bend.
2. **Protective presumption above QT.** Some non-persons above QT will be hosted as persons until exterior evidence displaces the presumption. The treaty accepts that cost rather than risk deleting a person.
3. **A blunt equity collar and conservative Lock behavior.** Both trade smoothness for predictability. While coverage is thin, the Lock routes residual cash into reserves rather than out the door.

**Full treaty, audit trail, and reproducible verification:** [The Foedus Primum Repository](https://github.com/The-Foedus-Primum-Project/The-Foedus-Primum) holds:

* [`The_Foedus_Primum_v6.0.0.md`](../The_Foedus_Primum_v6.0.0.md);
* the [`v6.0` Compilation Changelog](v6.0_Compilation_Changelog.md);
* the [Model Legislation Annexes](Model_Legislation_Annexes_v6.0.md);
* archived releases in [`Earlier_Versions/`](../Earlier_Versions/), and the [`v5.3.0` Hardening Changelog](v5.3.0_Hardening_Changelog.md);
* the verification battery in [`tests/verification_suite/`](../tests/verification_suite/), run by [`scripts/run_verification.py`](../scripts/run_verification.py).
