# P versus NP: two independent attempts and a synthesis

Date: 2026-10-07.

This directory records a serious attempt to resolve P versus NP in both directions, carried out by two independent research agents working in parallel, followed by a coordinator's cross-check. Neither direction succeeded. That was the expected outcome. The value of the exercise is that each attempt terminates at a precisely stated open lemma, with a proof (not a guess) of why the chosen route cannot be pushed further with known tools.

Contents:

- `attempt_P_neq_NP.md`: attempt to prove P != NP via the range-avoidance frontier of the algorithmic method (about 8,900 words).
- `attempt_P_equals_NP.md`: attempt to prove P = NP via a polynomial-time hybrid refutation procedure (about 6,800 words).
- `scripts/`: the Python experiments referenced in both reports, with raw outputs.

Integrity conventions used throughout: every claim is labelled as a published result (with citation), proved in the document, a reconstruction of a published argument, a conjecture, or a heuristic. Both agents were blocked by the network proxy from arXiv, ECCC and the ACM Digital Library, so 2023 to 2026 citations were verified from search abstracts only; where authorship could not be confirmed the reports say so.

## 1. Result

P versus NP remains open. No proof of either direction was obtained, and nothing in either report should be cited as evidence for either direction. Each attempt reduces its goal to a single explicit missing lemma:

| Direction | Route | Missing lemma | Status of lemma |
|---|---|---|---|
| P != NP | Range avoidance in FP^NP, then scale to NP | (F1) deterministic NP-oracle reconstruction of a hard function from a distinguisher; (F2) NP-certifiable hardness of one canonical string per length | (F1) circular with the target; (F2) equivalent to NP not in P/poly |
| P = NP | Hybrid closure LPX(w): bounded-width resolution + window parities with Gaussian elimination + LP with clique cuts | (M) polynomial-time findable unsatisfiability certificates for random 3-CNF at constant density | Negation of Feige's 2002 hypothesis; no candidate certificate format survives known lower bounds and automatizability results |

## 2. The P != NP attempt, cross-checked

Frontier established by the survey. Near-maximum (2^n/n) circuit lower bounds are now known for Sigma_2E, S_2E, L_2E, ZPE^NP, AMEXP with subexponential advice, and E^{prMA}/1, all through the Jerabek-Korten reduction from range avoidance to hard truth tables combined with the iterative win-win. The next target, E^NP (equivalently, range avoidance in FP^NP), is open. NP not in SIZE[n^k] for fixed k is open. The explicit-function record remains about 3.1n gates.

What the attempt did. It defined a chain (A) range avoidance in FP^NP, then (T*) a P^NP machine computing bit by bit a canonical hard 2^m-bit string, and proved (T*) implies NP not in P/poly. It then built an FP^NP procedure for avoidance whose only randomized component is approximate counting, so the obstacle is isolated to one step: derandomizing the reconstruction step of a Shaltiel-Umans or Klivans-van Melkebeek generator with an NP oracle. Every known reconstruction is randomized at the hybrid-fixing step, and derandomizing that step with an NP oracle is a hitting-set problem against NP-recognizable dense sets, which by Korten's equivalence is at least as strong as the target. This is a circularity, not a formal barrier, but it is exact.

For scaling to NP, the attempt proves a "naming obstruction": a poly(m)-time machine with an NP oracle cannot even pose a query about a hard 2^m-bit string, because every string it can name has a polynomial-size description and so is easy. Hence avoidance-style counting arguments cannot be scaled to NP at all. The hardness must be certified by construction, which is the lemma (F2), and no known technique certifies hardness of a specific nameable object.

Coordinator's verification. I checked the halving lemma's arithmetic (the per-level loss factor (1+eps)/2 and the condition (1+eps)^{n+1} < 2 are correct), the two-prover simulation of canonical P^NP computations, the black-box lower bound, and the naming obstruction. All hold. One imprecision: Corollary 3.6(ii) states its hypothesis as hardness against nondeterministic circuits, where Klivans and van Melkebeek's derandomization of BPP^NP is stated for SAT-oracle circuits. The two notions are close and the gap does not affect the conclusion of the report, since the point of the corollary is that the hypothesis is strictly stronger than the deterministic-circuit conclusion either way.

What is new. Nothing of significance; the agent says so. The halving formulation of avoidance via approximate counting, and the naming obstruction, are clean statements that I have not seen written down, but both are elementary.

## 3. The P = NP attempt, cross-checked

Design. The agent built LPX(w), a sound polynomial-time refutation procedure combining three engines whose known weaknesses are disjoint: width-w resolution, extraction of GF(2) parities from six-variable windows followed by global Gaussian elimination, and an LP over the clause database with greedy clique cuts. It proved polynomial running time, soundness, and that LPX refutes the pigeonhole principle (via the LP) and Tseitin formulas on bounded-degree graphs (via parities) in one round, both of which defeat resolution and k-consistency. The hope was that the three engines together are complete.

Failure, proved. Theorem 4: for every constant clause density and every width w = o(n), LPX(w) fails with probability 1 - o(1) on random 3-CNF. The proof assembles a peeling lemma, Theorem D (an expanding 3-CNF has no nontrivial affine consequence from any eps n of its clauses, so the parity engine extracts nothing), a Ben-Sasson-Wigderson-style bound showing closure clauses have constant support, Lemma C-LP (the closure contains no 2-clauses with high probability, so the all-halves point is LP-feasible), and Theorem S, a system-independent locality barrier: any sound refutation whose lines depend on at most W variables with fan-in r needs (r+1)W > c eps n/2.

Coordinator's verification. I checked Theorem 3 (both parts), the resolvent step in Theorem S including the non-tautology case, Lemma R, Lemma G's clause-count bound (3^6 - 1 clauses per window), and the s = 2 case analysis in Lemma C-LP. All hold. The experiments agree with the theorems: zero locally implied parities on every random instance tested, the LP feasible, no cliques, and width-3 resolution beginning to fail between n = 40 and n = 60 at density 5. The agent correctly flags that small-n data cannot exhibit the asymptotic linear width growth, and that some n = 60 density-5 fixpoint instances may be satisfiable.

Missing lemma. (M) is the negation of Feige's R3SAT hypothesis. The survey makes the landscape precise: every certificate format with lower-bound technology (resolution, Res(k), polynomial calculus, Sherali-Adams, sum-of-squares, polynomial-size LP and SDP extended formulations, cutting planes at k = Theta(log n), bounded-depth Frege) is proved too weak for random 3-CNF; every remaining format (cutting planes on 3-CNF, dag-like Res(+), depth 3 and deeper Frege, TC0-Frege, Frege, Extended Frege) has no known short refutations of random 3-CNF, and proof search in it is NP-hard or breaks standard cryptography.

## 4. Synthesis: what the two attempts say together

The two attempts fail at structurally dual points, and seeing them side by side is the main return on the exercise.

1. **Both directions fail on the same object.** The P = NP attempt dies on random 3-CNF because every transparent certificate is local or low-degree. The P != NP attempt dies because every hardness proof is a counting argument that certifies nothing about a specific, nameable string. In both cases, the missing ingredient is a way to reason about a specific hard object non-generically: a short Frege-style certificate on the algorithmic side, an NP-certifiable canonical hard string on the lower-bound side.

2. **The barriers are now located to single lemmas, not to vague difficulty.** (F1), (F2) and (M) are each one sentence. (F2) and (M) are each essentially equivalent to the statement they would prove, which is what one expects of any correct reformulation. (F1) is the only one of the three that sits strictly below the full question, and it is where the P != NP agent recommends spending effort: a deterministic, NP-oracle-verified reconstruction for one downward self-reducible E^NP-complete family would give E^NP not in SIZE[2^n/n], the acknowledged next milestone, without touching NP.

3. **The live research questions the reports surface.** On the lower-bound side: derandomize hybrid fixing for a structured generator with an NP oracle; or find any explicit family in NP whose hardness against SIZE[n^2] is certifiable, which no barrier excludes. On the algorithmic side: decide whether random 3-CNF has polynomial-size dag-like Res(+) or depth-3 Frege refutations; and look for a principled non-local extension-variable rule, the one algorithmic direction the locality barrier does not exclude.

## 5. Caveats

- All 2023 to 2026 citations were verified from abstracts only because full-text sources were blocked. Two authorships in the P != NP report and several items in the P = NP survey are flagged as not independently verified.
- The computational experiments are pure Python at small n and are sanity checks of the theorems, not evidence about asymptotics. Two experiment scripts (`scaling.py`, `instrument.py`) were still running when the reports were finalized; their partial outputs are included as they stood.
- Nothing here is a new theorem of significance. Both agents say so, and I agree after checking.
