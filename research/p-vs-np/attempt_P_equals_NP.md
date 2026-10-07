# An honest attempt at P = NP via a polynomial-time refutation procedure, and exactly where it breaks

Date: 2026-10-07.
Scripts: `lpx.py`, `experiments.py`, `instrument.py`, `scaling.py` in the same directory as this file.

**Summary of the outcome.** The attempt did not succeed, as expected. What it produced is (i) a precisely defined polynomial-time, sound, but incomplete decision procedure LPX(w) that handles the two classical families on which resolution-based solvers fail (pigeonhole, Tseitin on expanders); (ii) a rigorous proof that LPX(w), for any constant w, fails with probability 1 - o(1) on unsatisfiable random 3-CNF of constant clause density, so it is not a P = NP algorithm; (iii) a rigorous "locality barrier" (Theorem S) and a "no local parities" theorem (Theorem D) that pin down, for any attempted repair of the procedure, what the unsatisfiability certificates would have to look like; and (iv) a statement of the single missing lemma, which turns out to be essentially the negation of Feige's R3SAT hypothesis (Feige 2002) together with an automatization result that is known to be NP-hard or cryptographically hard for every proof system in which such certificates are known to exist. Nothing below should be read as evidence that P = NP.

Conventions on integrity: every claim labelled **Theorem**/**Lemma** with a proof is, to the best of my ability, fully proved here; claims labelled *Fact* are results from the literature with a citation; anything labelled *Conjecture*, *Heuristic* or *Unverified* is exactly that. Citations marked "[not independently verified]" come from search-result snippets whose full text I could not open (arxiv.org and eccc.weizmann.ac.il were blocked from this environment).

---

## 1. Literature survey (emphasis 2023-2026)

### 1.1 Exact worst-case algorithms for SAT, k-SAT, Circuit-SAT

* **PPSZ and its descendants.** Paturi, Pudlák, Saks and Zane (JACM 2005) gave the randomized algorithm PPSZ: pick a random variable order, and for each variable either derive its value by bounded-width resolution ("D-implication") or guess it. For Unique-3-SAT it runs in O(1.308^n). Hertli (SICOMP 2014) showed the Unique-SAT bounds hold for general k-SAT. Hansen, Kaplan, Zamir and Zwick (STOC 2019) introduced *biased PPSZ*, obtaining the first visible improvements for all k >= 3 (3-SAT: 1.307^n). Scheder (FOCS 2021, "PPSZ is better than you think") showed the *unmodified* PPSZ algorithm is exponentially faster than the original analysis for all k >= 3. The current best bound for 3-SAT that I found is a July 2026 preprint by Tao Jiang and Shaowei Cai, "A Better Analysis for PPSZ for 3-SAT" (arXiv:2607.10697) [not independently verified], giving O*(1.307031578^n) for general 3-SAT versus Scheder's 1.307031594^n, by re-combining Scheder's estimates with an LP dual certificate. The improvements are in the sixth decimal place of the base; nothing suggests the exponent is headed to zero.
* **Learning-augmented k-SAT.** Attias, Gao and Reyzin (arXiv:2505.06146, 2025) showed that if an oracle reveals a random epsilon-fraction of a satisfying assignment, PPSZ's exponent base improves by a factor 2^{-c(epsilon,k)}. This is interesting structurally (it quantifies how much "partial solution information" is worth) but is irrelevant for worst-case P = NP, since the advice is not computable.
* **Circuit-SAT and formula-SAT.** For general circuits no algorithm with 2^{(1-mu)n} time for constant mu > 0 is known; nontrivial savings are known only for restricted classes (AC0: Impagliazzo, Matthews, Paturi 2012; ACC0 via Williams's framework, 2011/2014; depth-2 threshold circuits; small de Morgan formulas, etc.). The 2025 literature I found for "Circuit SAT" is engineering (preprocessing with logic synthesis, hardware equivalence checking) and does not change the worst-case picture.
* **Random k-SAT (average case).** Ding, Sly and Sun (Annals of Math. 2022) proved the satisfiability conjecture for large k. Algorithmically, Coja-Oghlan's Fix (2010) works up to density (1-o(1)) 2^k ln k / k; Bresler and Huang (2022) proved this is the limit for low-degree polynomial algorithms; Chatterjee, Coja-Oghlan, Greenhill, Pfenninger, Rolvien, Zakharov and Zampetakis (arXiv:2506.01359, 2025) revisit the Gibbs-uniqueness threshold. On the refutation side, Feige (STOC 2002) hypothesised that no polynomial-time algorithm refutes random 3-CNF at any constant density; Raghavendra, Rao and Schramm (STOC 2017) give the n^{k/2}-density polynomial-time strong refutation and a smooth tradeoff below it via SoS; Kothari, Mori, O'Donnell and Witmer (STOC 2017) prove matching SoS lower bounds for refuting *any* CSP. There is no known polynomial-time refutation of random 3-CNF at constant density, and in 2026 that remains the case to my knowledge.
* **Matrix multiplication.** omega < 2.371339 (Alman, Duan, Vassilevska Williams, Xu, Xu, Zhou, 2024) was improved to omega < 2.371177 in an August 2026 preprint using large-scale non-convex optimisation and AlphaEvolve (arXiv:2608.16884; authors include Google DeepMind researchers, Josh Alman and Virginia Vassilevska Williams) [not independently verified]. Fast matrix multiplication speeds up some NP-hard problems polynomially (e.g. k-clique) but has no bearing on the exponent of SAT.
* **Claimed polynomial-time algorithms 2024-2026.** The only 2025 "proof" of P = NP I found with a public venue is Frank Vega's "SAT in Polynomial Time: A Proof of P = NP" (TechRxiv / preprints.org / engrxiv, many versions, latest January 2025). It is not peer reviewed and I found no published refutation; I did not analyse it and make no claim about it. Historical refutations (e.g. of Gubin's 2006 algorithm, by Hegerle and others, arXiv:cs/0701033) follow the usual pattern: the algorithm is a relaxation that misses some unsatisfiable instance.

### 1.2 Proof-complexity obstructions (what unsatisfiability certificates cannot be)

A correct polynomial-time SAT algorithm A yields, by Cook and Reckhow (1979), a polynomially bounded proof system ("the transcript of A"), hence NP = coNP. Lower bounds for proof systems therefore say which *kinds* of transcripts A cannot have.

* **Resolution.** Haken (1985): PHP needs exponential-size resolution refutations. Chvátal and Szemerédi (JACM 1988): random k-CNF at constant density needs exponential resolution. Ben-Sasson and Wigderson (JACM 2001): size S forces width O(sqrt(n log S)); random 3-CNF needs width Omega(n). Atserias and Dalmau (JCSS 2008): width-w refutability is exactly the existential (w+1)-pebble game. Alekhnovich (Comput. Complexity 2011): random 3-CNF is hard for Res(k) (k-DNF resolution) as well.
* **Cutting planes.** Pudlák (JSL 1997): exponential lower bounds via monotone interpolation (clique-colouring). Fleming, Pankratov, Pitassi and Robere (FOCS 2017) and Hrubeš and Pudlák (FOCS 2017): random k-CNF with k = Theta(log n) needs exponential CP refutations. For k = 3 this is, to my knowledge, open.
* **Algebraic systems.** Razborov (1998): PHP needs degree Omega(n) in polynomial calculus over any field. Ben-Sasson and Impagliazzo (1999), Alekhnovich and Razborov (2001): random k-CNF needs linear PC degree. Tseitin formulas are easy for PC over GF(2) and hard over other characteristics (Buss, Grigoriev, Impagliazzo, Pitassi 2001).
* **Semialgebraic systems.** Grigoriev (2001) and Schoenebeck (FOCS 2008): random 3-SAT at density o(sqrt n) needs SoS degree Omega(n); Kothari, Mori, O'Donnell, Witmer (2017) generalise to every CSP whose predicate supports a t-wise uniform distribution. Dantchev, Martin and Rhodes (TCS 2009): Sherali-Adams rank of PHP is linear.
* **Extended formulations (what LP/SDP-based algorithms cannot do).** Fiorini, Massar, Pokutta, Tiwary and de Wolf (STOC 2012, JACM 2015): the correlation/cut polytope and TSP need exponential-size LP extended formulations. Rothvoss (STOC 2014, JACM 2017): the perfect matching polytope needs exponential LP extension complexity. Chan, Lee, Raghavendra and Steurer (FOCS 2013): polynomial-size LPs for Max-CSP are no better than O(1) rounds of Sherali-Adams; Lee, Raghavendra and Steurer (STOC 2015): polynomial-size SDPs for Max-CSP are no better than O(1)-degree SoS (and the cut polytope needs exponential PSD rank). Kothari, Meka and Raghavendra (STOC 2017): weakly exponential LP lower bounds for CSPs. Brown-Cohen and Raghavendra (arXiv:1911.02911, 2019; venue not verified): poly-size LP extended formulations cannot refute random CSPs below the SoS threshold.
* **Bounded-depth Frege.** Ajtai (1988), Pitassi-Beame-Impagliazzo (1993), Krajíček-Pudlák-Woods (1995): PHP needs exponential bounded-depth Frege proofs. Håstad (FOCS 2017; JACM 2021): Tseitin on the grid needs depth-d Frege size exp(n^{Omega(1/d)}); Pitassi, Ramakrishnan and Tan (2021) and Håstad and Risse (FOCS 2023; SICOMP 2025, "On bounded depth proofs for Tseitin formulas on the grid; revisited") sharpen this to exp(Omega~(n^{1/d})) via a multi-switching lemma, and Galesi, Itsykson, Riazanov and Sofronova (MFCS 2019; APAL 2022) extend to all graphs and show the bound is tight up to the constant in the exponent. Håstad (TheoretiCS 2025) gives new small-depth Frege bounds for PHP. Whether random 3-CNF is hard for depth-3 Frege is, to my knowledge, open.
* **AC0[p]-Frege, Frege, Extended Frege.** Superpolynomial lower bounds for AC0[p]-Frege were open for roughly thirty years. Lu, Santhanam and Tzameret (ITCS 2026; arXiv:2509.16824, "AC0[p]-Frege cannot efficiently prove that constant-depth algebraic circuit lower bounds are hard") show unconditionally that an explicit DNF family has no polynomial-size AC0[p]-Frege proofs infinitely often, by combining the Limaye-Srinivasan-Tavenas constant-depth algebraic lower bound (and Forbes's 2024 finite-field version) with Grochow and Pitassi's simulation of AC0[p]-Frege by constant-depth IPS [snippet-level verification only]. Note the formulas are "meta" statements and the bound is only infinitely often, so it does not yet give the standard combinatorial families. For TC0-Frege, Frege, and Extended Frege, no superpolynomial lower bound is known for any family (Krajíček's 2025 book *Proof Complexity Generators* surveys the generator programme; Razborov's conjecture that NW-generators are hard for Extended Frege remains open). A 2026 ECCC report by Davis and Robere (TR26-055) reportedly shows Res(log) refutes the formulas "PHP needs 2^{n^eps}-size depth-d Frege proofs" [not independently verified].
* **Resolution over parities Res(+).** Dag-like Res(+) is the weakest system in which Tseitin formulas are easy and for which no superpolynomial lower bound is known. Efremenko, Garlík and Itsykson (STOC 2024) proved the first exponential lower bound for *regular* Res(+); Bhattacharya, Chattopadhyay and Dvořák (CCC 2024) gave an improved separation; Alekseev and Itsykson (STOC 2025) lift to bounded-depth and regular Res(+) via games; CCC 2025 has super-critical tradeoffs and an "amortized closure" technique; Efremenko and Itsykson (ECCC TR25-188, 2025) prove 2^{(1-eps)n} ("SETH-type") lower bounds for a fragment capturing depth-n Res(+); a November 2025 preprint (arXiv:2511.20023) gives bounded-depth Res(+) lower bounds for bit-PHP [snippet-level verification only]. Dag-like Res(+) lower bounds remain open.

### 1.3 Automatizability (the search side)

Even where short certificates exist, finding them is hard: Atserias and Müller (FOCS 2019; JACM 2020): resolution is not automatable unless P = NP. Göös, Koroth, Mertz and Pitassi (STOC 2020): same for cutting planes. de Rezende, Göös, Nordström, Pitassi, Robere and Sokolov (STOC 2021): same for Nullstellensatz, polynomial calculus and Sherali-Adams. Papamakarios (CCC 2024): depth-d Frege is NP-hard to automate for every constant d. de Rezende (ECCC TR21-033): tree-like resolution cannot be automated in n^{o(log n)} time under ETH. Bonet, Pitassi and Raz (SICOMP 2000) and Bonet, Domingo, Gavaldà, Maciel and Pitassi (2004): Frege and TC0-Frege are not (weakly) automatable unless factoring Blum integers / Diffie-Hellman is easy; Krajíček and Pudlák (1998): Extended Frege has no feasible interpolation unless RSA is insecure; Arteche, Carenini and Gray (CCC 2024, "Quantum automating TC0-Frege is LWE-hard") extend this to quantum proof search. Important logical point: the NP-hardness results are vacuous if P = NP, and the cryptographic ones only say that an automating algorithm would break standard cryptography. They are evidence, not barriers in the formal sense.

### 1.4 Fine-grained hypotheses and recent evidence

ETH and SETH (Impagliazzo, Paturi 2001; Impagliazzo, Paturi, Zane 2001; Calabro, Impagliazzo, Paturi 2009); NSETH (Carmosino, Gao, Impagliazzo, Mihajlin, Paturi, Schneider, ITCS 2016): refuting NSETH would give new circuit lower bounds. Vyas and Williams (JAIR 2021) refute "Super-Strong ETH" for random and planted k-SAT; Williams has publicly estimated SETH's probability at roughly 25% (minority view). No refutation of SETH or ETH exists. Williams (STOC 2025, "Simulating Time With Square-Root Space", building on Cook and Mertz, STOC 2024) shows TIME[t] is contained in SPACE[sqrt(t log t)], giving n^{2-eps} time lower bounds for some linear-space problems; this is progress on P vs PSPACE, not on P vs NP. Chen, Hirahara and Ren (STOC 2024) and Li (STOC 2024) show S2E requires near-maximum circuit size via range avoidance. Quantum: Bennett, Bernstein, Brassard and Vazirani (1997) show NP is not in BQP relative to an oracle and Grover's quadratic speedup is optimal for black-box search; nothing quantum gives P = NP classically, and most claimed exponential quantum speedups outside BQP-complete problems have been dequantized.

### 1.5 What any correct algorithm's certificates must look like (synthesis)

Combining 1.2 and 1.3: if A is a correct polynomial-time SAT algorithm, then for unsatisfiable random 3-CNF at density 5, A's transcript is a certificate of polynomial size that is not (polynomially simulable by) resolution, Res(k), polynomial calculus over any field, Sherali-Adams, SoS, poly-size LP or SDP extended formulations, or (for k = Theta(log n)) cutting planes. The surviving candidates are cutting planes on 3-CNF, dag-like Res(+), depth >= 3 Frege, TC0-Frege, Frege and Extended Frege, and non-derivational systems. In every one of these, no polynomial-size refutation of random 3-CNF is known, and in every one where automatization has been studied, it is NP-hard or cryptographically hard. This is the landscape the attempt must navigate.

---

## 2. Chosen strategy and why it was chosen

### 2.1 Design principle

The lower bounds of Section 1.2 are mostly *degree/width* bounds for homogeneous systems (one kind of line, one kind of inference). The cheapest way to evade all of them at once is a *heterogeneous* polynomial-time closure that combines three sound engines whose individual weaknesses are disjoint:

* **(R)** bounded-width resolution closure (width <= w): refutes everything with a width-w refutation, i.e. everything that k-consistency refutes (Atserias-Dalmau);
* **(G)** extraction of every affine GF(2) constraint implied by a small "window" of the current clause database, followed by *global* Gaussian elimination: refutes Tseitin formulas on every bounded-degree graph (where resolution, CP, PC over fields of odd characteristic and bounded-depth Frege all fail);
* **(C)** the LP relaxation of the current clause database, strengthened by clique inequalities read off greedily from the 2-clause conflict graph: refutes PHP_n^{n+1} (where resolution, PC and bounded-depth Frege fail), by the standard counting argument that cutting planes formalises.

Iterate (R), (G), (C), feeding narrow parities back as clauses, until a fixed point or a contradiction. Call the result **LPX(w)**. It is sound by construction and runs in time n^{O(w)}. Its certificates live in a hybrid of width-w resolution, Res(+)-style parity reasoning, and a single LP (Farkas) certificate; no single existing lower bound covers this hybrid, which is why it is a reasonable first candidate. The hope that it is complete is **Conjecture H** below, and the content of Section 4 is the proof that Conjecture H is false.

### 2.2 Alternatives considered and set aside

* *PPSZ / Unique-SAT direction.* Valiant-Vazirani (1986) reduces SAT to Unique-SAT randomly; PPSZ on a uniquely satisfiable formula "forces" a variable whenever bounded-width resolution implies its value under the random order. For P = NP one would need a (1-o(1)) fraction of forced variables, i.e. the lemma "in uniquely satisfiable 3-CNFs almost all variables are D-implied by bounded-width resolution". This is false: the analysis of PPSZ is known to be essentially tight for formulas in which each variable has exactly one critical clause, and the two-decade sequence PPSZ-Hertli-HKZZ-Scheder-Jiang/Cai moves the exponent base by at most 10^{-3}. Rejected because its failure point is already known.
* *Pure algebraic (Gröbner / Nullstellensatz over GF(2) or Q).* Covered directly by PC degree lower bounds (Razborov 1998; Ben-Sasson-Impagliazzo 1999) and non-automatizability (de Rezende et al. 2021).
* *Pure LP/SDP hierarchies.* Covered by Sherali-Adams/SoS degree bounds and extended-formulation bounds (Section 1.2).
* *Extension-variable search (Extended Resolution).* Extended Frege has no known lower bounds, and Cook (1976) showed ER refutes PHP in polynomial size. But any *local* rule for introducing extension variables (names for functions of <= c existing variables, nested to depth d) produces lines of bounded support, and the locality barrier (Theorem S below) kills it on random 3-CNF exactly as it kills LPX. A *non-local* extension rule has no proposed form; this is the direction left open in Section 6.
* *Frege proof search.* No concrete search procedure exists to try, and Papamakarios (2024) / Bonet-Pitassi-Raz (2000) say any such procedure would be an NP-hardness or cryptanalytic breakthrough. Left as the "missing lemma" discussion.

### 2.3 Precise definition of LPX(w)

Input: a CNF F over variables {1..n}; parameter w >= 3.

Database DB := F. Repeat:

1. **(R)** Saturate DB under resolution restricted to non-tautological resolvents of width <= w. (Axioms of width > w are kept and may be used as premises.) If the empty clause appears, output UNSAT with certificate "R".
2. **(G)** For every window T that is the variable set of a DB clause or the union of the variable sets of two overlapping DB clauses, with |T| <= 6: let DB|T be the set of DB clauses whose variables lie in T; enumerate the satisfying assignments of DB|T on T; compute the affine GF(2) hull; record every nontrivial affine constraint (parity) implied. Gaussian-eliminate all recorded parities over GF(2). If the system is inconsistent, output UNSAT with certificate "G". Convert every reduced parity of support <= w into its 2^{|supp|-1} clauses and add them to DB.
3. **(C)** Build the conflict graph on literals from the 2-clauses in DB; greedily grow maximal cliques; solve the LP {x in [0,1]^n : every DB clause has literal-sum >= 1; every found clique has literal-sum <= 1}. If infeasible, output UNSAT with certificate "C" (a Farkas certificate).
4. If DB did not change, output "NO REFUTATION FOUND" (the procedure is incomplete and makes no SAT claim).

The constant 6 in (G) is a convenience; any constant works. The implementation is `lpx.py`.

**Theorem 1 (polynomial time).** For fixed w, LPX(w) runs in time n^{O(w)}.
*Proof.* DB only contains clauses of width <= w plus axioms, so |DB| <= |F| + (2n)^w; step 1 costs O(|DB|^2 n) per saturation; step 2 examines at most |DB|^2 windows, each costing 2^6 |DB|; Gaussian elimination costs O(|DB|^2 n); step 3 is an LP of polynomial size, solvable in polynomial time by the ellipsoid or interior-point method; each round either stops or adds a clause of width <= w, so there are at most (2n)^w rounds. QED.

**Theorem 2 (soundness).** Every clause, parity and inequality in the run is implied by F, so an UNSAT output is correct. *Proof.* Each rule is semantically sound; the parities extracted from DB|T are implied by DB|T; clique inequalities are implied by the 2-clauses that define the clique; the LP is a relaxation of the 0/1 solutions. QED.

**Theorem 3 (two classical hard families are easy).**
(a) LPX(w) refutes PHP_n^{n+1} for every w >= 2, in the first round, by rule (C).
(b) LPX(w) refutes every Tseitin formula on a simple graph with minimum degree >= 2 and maximum degree <= 6 with odd total charge, for every w >= 3, in the first round, by rule (G).
*Proof.* (a) The only 2-clauses are (not x_{i,j} or not x_{i',j}); in the conflict graph the neighbourhood of the literal x_{i,j} is exactly {x_{i',j} : i' != i}, so the greedy clique starting from x_{i,j} is the hole-j set {x_{i,j} : i in [n+1]} and yields sum_i x_{i,j} <= 1 for every hole j. The pigeon axioms give sum_j x_{i,j} >= 1 for every pigeon i. Summing, n+1 <= sum_{i,j} x_{i,j} <= n, so the LP is infeasible. (b) For a vertex v with incident edge-variables T_v (|T_v| <= 6), every one of its 2^{deg(v)-1} clauses has variable set exactly T_v, so T_v is a window and DB|T_v contains all of them (and no clauses of other vertices, since a different vertex's edge set is not contained in T_v in a simple graph). The solutions of DB|T_v are exactly {parity of T_v = charge(v)}, an affine subspace, so the extractor returns that parity. Summing all vertex parities over GF(2) gives 0 = sum of charges = 1, so Gaussian elimination reports inconsistency. QED.

Both parts are confirmed computationally (Section 5). Resolution of width w fails on both families for the same w (also confirmed), so LPX(w) is strictly stronger than k-consistency.

**Conjecture H (what would give P = NP; false, see Section 4).** There is a constant w such that LPX(w) refutes every unsatisfiable 3-CNF.

---

## 3. The attempt in detail: trying to prove Conjecture H, and the structure that emerges

### 3.1 Why one might hope

A natural proof strategy for Conjecture H would be a *dichotomy*: show that an unsatisfiable 3-CNF either has a width-w refutation, or contains "hidden linear structure" exposed by (G), or "hidden counting structure" exposed by (C). The informal intuition is that the three canonical obstacles to resolution (PHP: counting; Tseitin: parity; random 3-CNF: expansion) are each defeated by one engine. The first two are. The third is the one that matters, and it is where the dichotomy fails. The rest of this section builds the tools that show *why* it fails, which is the real content of the attempt.

### 3.2 Expansion and the boundary-peeling lemma

Let F be a 3-CNF with n variables. For a subset S of clauses, let N(S) be its variables and let dS ("boundary") be the variables occurring in exactly one clause of S. For a Boolean function g on the variables, write S |= g if every assignment satisfying all clauses of S satisfies g. Define mu(g) = min{|S| : S |= g} (mu = infinity if no S works; mu(bottom) is the size of the smallest unsatisfiable subformula).

**Definition (expansion EXP(eps,c)).** F satisfies EXP(eps,c) if (a) every S with 1 <= |S| <= eps n has |dS| >= c|S|, and (b) every S with 2 <= |S| <= eps n has |dS| >= 2.

*Fact E (Chvátal-Szemerédi 1988; Ben-Sasson-Wigderson 2001, Section 5).* For every constant Delta > 0 there are constants eps, c > 0 such that a random 3-CNF with m = Delta n clauses satisfies (a) with probability 1 - o(1). *Sketch:* for |S| = s <= eps n, a first-moment bound shows |N(S)| >= (3/2 + delta)s w.h.p., and 3s = (number of incidences) >= |dS| + 2(|N(S)| - |dS|) gives |dS| >= 2|N(S)| - 3s >= 2 delta s.

**Lemma E' (property (b) for random 3-CNF).** With probability 1 - O(1/n), a random 3-CNF with m = Delta n clauses satisfies (b) for a suitable constant eps = eps(Delta) > 0.
*Proof.* Count incidences: if |S| = s and |dS| <= 1 then 3s >= |dS| + 2(|N(S)| - |dS|), so |N(S)| <= (3s+1)/2 =: v(s). The expected number of s-sets S of clauses with |N(S)| <= v is at most C(m,s) C(n,v) (C(v,3)/C(n,3))^s <= (e Delta n/s)^s (en/v)^v (v/n)^{3s}. Writing v = 1.5 s + 0.5 (or its floor), the power of n is n^{s + v - 3s} = n^{(1-s)/2}, and the remaining factors are at most K^s s^{s/2} ... more precisely the whole expression is at most (n/s)^{1/2} [K Delta (s/n)^{1/2}]^s for an absolute constant K. For s = 2 this bound is O(n^{-1/2}), but the direct count is better: two clauses with |dS| <= 1 must share all three variables, and the expected number of such pairs is O(m^2/n^3) = O(1/n). For 3 <= s <= eps n with K Delta eps^{1/2} <= 1/2, the terms are at most (n/s)^{1/2} (s/n)^{s/2} 2^{-s} <= n^{(1-s)/2} 2^{-s} s^{(s-1)/2} and their sum over s >= 3 is O(1/n) (the s = 3 term is O(1/n) and the ratio of consecutive terms is at most 1/2 once s <= eps n). By Markov's inequality the probability that any violating S exists is O(1/n). QED.

(For the record, the same computation with |dS| <= 2, i.e. |N(S)| <= (3s+2)/2, shows that the only sets with |dS| <= 2 that occur with non-vanishing probability are *pairs* of clauses sharing exactly two variables (|dS| = 2 exactly); their expected number is about 9 Delta^2, and all s >= 3 contribute O(1/n) in total. This is used in Lemma C-LP.)

**Lemma A (peeling).** Let x in dS occur only in the clause C in S, and let g be a Boolean function not depending on x. If S |= g then S minus {C} |= g.
*Proof.* Let alpha satisfy S minus {C}. Let alpha' be alpha with x flipped to the value that satisfies C (if alpha already satisfies C take alpha' = alpha). Then alpha' satisfies S (x occurs only in C), hence g; and g(alpha) = g(alpha') since g does not depend on x. QED.

**Lemma B (boundary variables of implied parities force literals).** Let P be a nonconstant affine GF(2) function (a parity constraint) with x in supp(P), and suppose x in dS occurs only in C in S. If S |= P then S |= not l for every literal l of C other than the literal of x.
*Proof.* Let alpha satisfy S, so P(alpha) holds. Flipping x gives alpha' with P(alpha') false, so alpha' violates S, hence violates C (the only clause containing x). Thus alpha' falsifies all literals of C, in particular the literals l not involving x; these have the same value under alpha. QED.

**Lemma C (implied clauses contain the boundary; no narrow consequences).** (i) If S |= D for a clause D and S is minimal with this property, then dS is contained in vars(D). (ii) Under EXP(eps,c), every clause D with mu(D) <= eps n has width(D) >= c mu(D). (iii) Under EXP(eps,c), no S with |S| <= eps n implies a unit clause, and no S with |S| <= eps n is unsatisfiable.
*Proof.* (i) If x in dS is not in vars(D), Lemma A removes the clause containing x, contradicting minimality. (ii) Take S minimal with S |= D, |S| = mu(D); by (i) and (a), width(D) >= |dS| >= c|S|. (iii) Let S be minimal with S |= l (unit) and |S| <= eps n. If |S| = 1, a 3-clause implies no unit. If |S| >= 2, by (i) dS is contained in {var(l)}, contradicting (b). For unsatisfiability apply Lemma A with g = bottom repeatedly: a minimal unsatisfiable S has dS empty, contradicting (a) (c > 0) unless S is empty, which is satisfiable. QED.

**Theorem D (no locally implied parities in expanding 3-CNF).** Under EXP(eps,c), no set S with |S| <= eps n implies any nonconstant affine GF(2) constraint.
*Proof.* Suppose S |= P with P nonconstant affine, |S| <= eps n, S minimal. S is nonempty (the empty formula implies no nonconstant function). By (a), dS is nonempty; pick x in dS, occurring only in C in S. If x in supp(P), Lemma B gives S |= not l for a literal l of C other than x's (C has three literals, so such l exists), i.e. S implies a unit clause, contradicting Lemma C(iii). If x is not in supp(P), Lemma A removes C, contradicting minimality. QED.

I believe Lemmas A-C are standard (they are the mechanics behind Ben-Sasson-Wigderson's width bound) and Theorem D is at best folklore; I do not claim novelty, but I could not find it stated in this form.

### 3.3 The locality barrier

**Definition.** A *semantic refutation of support width W and fan-in r* of F is a sequence L_1, ..., L_t of Boolean functions on the variables of F with L_t = bottom, each L_i depending on at most W variables, and each L_i either a clause of F or semantically implied by the conjunction of at most r earlier lines.

This covers width-W resolution, k-consistency, Res(k) with bounded total support, bounded-support fragments of CP/PC/SoS, and any "local extension variable" scheme in which every line is a function of boundedly many original variables. It does *not* cover global Gaussian elimination, LP, or lines of linear support.

**Theorem S (locality barrier).** If F satisfies EXP(eps,c), then F has no semantic refutation of support width W and fan-in r with (r+1) W <= c eps n / 2.
*Proof.* Let k = floor(c eps n / 2). Call a partial assignment h with |dom(h)| <= k *good* if h satisfies every clause D with mu(D) <= eps n/2 and vars(D) contained in dom(h).
(1) The empty assignment is good, since mu(bottom) > eps n by Lemma C(iii).
(2) Restrictions of good assignments are good (trivially).
(3) *Extension:* if h is good, |dom(h)| < k, and x is a variable outside dom(h), then one of h + {x=0}, h + {x=1} is good. Suppose not. Then there are clauses D_1, D_0 with mu <= eps n/2, vars inside dom(h) + {x}, D_1 falsified by h + {x=1} and D_0 by h + {x=0}. Since h is good, D_1 must contain the literal not x and D_0 the literal x. Their resolvent D = (D_0 or D_1) minus {x, not x} is falsified by h, has vars inside dom(h), width <= |dom(h)| < k, and mu(D) <= mu(D_0) + mu(D_1) <= eps n. If mu(D) <= eps n/2, h is not good: contradiction. If eps n/2 < mu(D) <= eps n, Lemma C(ii) gives width(D) >= c mu(D) > c eps n/2 >= k > width(D): contradiction.
(4) *Invariant:* for every i, every good h with dom(h) = supp(L_i) satisfies L_i. For an axiom this is the definition of good (mu = 1). For an inference L_i from L_{j_1}, ..., L_{j_s} (s <= r): given good h on supp(L_i), extend it by (3) to a good h' on the union of the s+1 supports (size <= (r+1)W <= k). Each restriction h'|supp(L_{j}) is good by (2), hence satisfies L_j by induction; by soundness h' satisfies L_i; since L_i depends only on supp(L_i), h satisfies L_i.
(5) For L_t = bottom, supp is empty, the empty assignment is good by (1), and must satisfy bottom: contradiction. QED.

Theorem S is a semantic, system-independent rephrasing of Ben-Sasson-Wigderson and Atserias-Dalmau; I regard it as known in substance. Its role here is to state the barrier in the form that constrains algorithm design: **every line of every certificate for an expanding 3-CNF must mention Omega(n) variables, or be inferred from Omega(n)/W-many predecessors at once.** Resolution violates the first, CP's addition rule satisfies it, and LP (one Farkas certificate of fan-in m) satisfies the second.

### 3.4 What this says about the three engines

* (R) is a semantic refutation of support width w and fan-in 2, so by Theorem S it derives nothing contradictory while 3w <= c eps n/2. Moreover:

**Lemma R.** Under EXP(eps,c) and w <= c eps n/2, every clause in the width-w closure has mu <= w/c, and the closure does not contain the empty clause.
*Proof.* Induction along the derivation. Axioms have mu = 1 <= w/c. A resolvent D of two closure clauses has mu(D) <= 2w/c <= eps n (using w <= c eps n/2), so by Lemma C(ii) width(D) >= c mu(D); width(D) <= w gives mu(D) <= w/c. The empty clause has mu > eps n >= 2w/c, so it is never derived. QED.

* (G) is non-local (Gaussian elimination has lines of support up to n), so Theorem S does not apply; but by Theorem D it has nothing to work with:

**Lemma G.** Under EXP(eps,c) and 729 w / c <= eps n, step (G) of LPX(w) extracts no parity at all, in any round.
*Proof.* Every window T has |T| <= 6, so DB|T consists of at most 3^6 - 1 = 728 clauses. By Lemma R each has mu <= w/c, so DB|T is implied by some S with |S| <= 728 w/c <= eps n. A parity implied by DB|T is implied by S, so by Theorem D it is constant. (The inductive hypothesis that DB consists only of closure clauses is maintained because no parities are fed back.) QED.

* (C) is non-local (one LP). It needs a different argument:

**Lemma C-LP.** Let F be a random 3-CNF with m = Delta n clauses and let w be a constant. With probability 1 - O(1/n), F satisfies EXP(eps,c) and the width-w closure of F contains no clause of width <= 2; hence the conflict graph is empty, there are no clique cuts, and the point x = (1/2, ..., 1/2) is LP-feasible.
*Proof.* A clause D of width <= 2 in the closure has mu(D) = s <= w/c and a minimal S with dS contained in vars(D), so |dS| <= 2. s = 1 is impossible (a 3-clause implies no narrower clause). For s = 2, |dS| <= 2 means the two clauses share at least two variables. If they share exactly two variables, say C_1 = (x^a or y^b or z^*) and C_2 = (x^{a'} or y^{b'} or w^*), then dS = {z, w} must be contained in vars(D), so D = (z^* or w^*) for some polarities; but setting z and w to falsify D leaves the two 2-clauses (x^a or y^b), (x^{a'} or y^{b'}) on two variables, which are always simultaneously satisfiable (two clauses on two variables exclude at most two of the four assignments); so D is not implied. If they share all three variables, the expected number of such pairs is O(m^2/n^3) = O(1/n). For s >= 3, |dS| <= 2 forces |N(S)| <= (3s+2)/2, and the first-moment computation of Lemma E' (with (3s+1)/2 replaced by (3s+2)/2, which only changes constants) shows the expected number of such S with 3 <= s <= eps n is O(1/n). Hence with probability 1 - O(1/n) there is no width-<= 2 clause in the closure. Every clause of width >= 3 has literal-sum 3/2 >= 1 at the all-1/2 point. QED.

Putting these together:

**Theorem 4 (LPX(w) fails on random 3-CNF).** For every constant Delta and every constant w, with probability 1 - o(1) over a random 3-CNF F with m = Delta n clauses, LPX(w) outputs "NO REFUTATION FOUND". For Delta >= 4.5 (above the known upper bound ~4.49 on the 3-SAT threshold, Díaz, Kirousis, Mitsche, Pérez-Giménez 2009; or simply Delta >= 5.2 by the first-moment bound) F is unsatisfiable w.h.p., so LPX(w) is incomplete on almost all such instances.
*Proof.* With probability 1 - o(1) F satisfies EXP(eps,c) (Fact E, Lemma E') and the conclusion of Lemma C-LP. For n large enough that 729 w/c <= eps n, Lemmas R, G and C-LP show that no round changes DB except by width-w resolution, that the empty clause is never derived, that no parity is ever extracted, and that the LP is feasible. So the procedure reaches a fixed point without refuting. QED.

The same proof shows more: LPX(w) fails for w up to c eps n/729, i.e. for any w = o(n), so no sub-linear-width version helps either. Conjecture H is therefore false, and the attempt fails here.

---

## 4. Exact point of failure and the missing lemma

### 4.1 The precise failing claim

The claim that fails is Conjecture H, and Theorem 4 gives the explicit counterexample family: random 3-CNF with m = 5n clauses, n large. Nothing about the failure is subtle or fixable by tuning: Theorem S shows every bounded-support engine fails on expanders; Theorem D shows parity-based engines have nothing to extract; the LP engine sees a perfectly feasible fractional point. The three engines fail for three different, each fully understood, reasons.

### 4.2 The missing lemma

**Missing Lemma M.** There is a polynomial-time algorithm that, for some constant Delta, outputs a (verifiable, polynomial-size) certificate of unsatisfiability for a 1 - o(1) fraction of random 3-CNF with Delta n clauses.

Lemma M is a necessary condition for any P = NP algorithm (since a correct polynomial-time algorithm's transcript is such a certificate). It is the negation of Feige's R3SAT hypothesis (Feige, STOC 2002), under which no such algorithm exists for any constant Delta, and which is widely believed. Under Lemma M, the certificates must avoid every system in Section 1.5. The honest status: for the systems where polynomial-size refutations of random 3-CNF could exist (cutting planes on 3-CNF; dag-like Res(+); depth-3 and deeper Frege; TC0-Frege; Frege; EF), *no one knows whether they exist*, and if they do, finding them is NP-hard (CP: Göös et al. 2020; depth-d Frege: Papamakarios 2024) or breaks cryptography (Frege/TC0-Frege: Bonet-Pitassi-Raz 2000; Bonet et al. 2004; Arteche-Carenini-Gray 2024). I therefore could not even formulate a plausible candidate for the search procedure that Lemma M requires.

### 4.3 Why it is hard (the structural reason, not just "it is open")

Theorem S says a certificate for an expanding 3-CNF must have lines of linear support, or inferences of linear fan-in. Linear-support lines in a polynomial-size certificate must be *compressed* objects (polynomials, inequalities, parities, circuits). The known lower bounds say the compression cannot be low-degree polynomials (PC, SoS, SA), small-coefficient linear inequalities derived two at a time (CP, at least for k ~ log n), or 2-clauses over parities in a regular or bounded-depth manner (Res(+) results of 2024-2025). What remains are lines that are *general small circuits* (Frege/EF), where our lower-bound technology simply has no tools, and where the Razborov-Rudich natural-proofs barrier (1997) and Krajíček-Pudlák-style conditional results suggest the lack of tools is itself structural. The attempt thus ends exactly at the boundary between "systems we understand and know are too weak" and "systems we do not understand at all".

---

## 5. Computational observations

All experiments were run with `python3 -I` on the scripts in this directory; raw outputs are in `random_out.txt`, `width_out.txt`, `scaling_out.txt`, `instrument_out.txt`. The implementation is pure Python (no SAT solver library), so instance sizes are small; `scipy.optimize.linprog` (HiGHS) is used for the LP. **The scaling and instrumentation runs were still in progress when this report was finalised at the coordinator's request; the partial data are reported as they stood.**

### 5.1 Sanity checks of the parity extractor
`{x or y, not x or not y}` yields exactly x + y = 1; the four clauses of a 3-XOR yield exactly x + y + z = 1; a single 3-clause yields nothing. (An earlier version that only looked at groups of <= 3 clauses missed the 3-XOR; the window definition in Section 2.3 is the corrected one.)

### 5.2 Pigeonhole (confirms Theorem 3a)
PHP_n^{n+1} for n = 3..8 (12 to 72 variables): LPX(2) refutes in round 0 by rule (C) in <= 0.1 s in every case; width-2 resolution saturation alone never refutes. (Resolution width for PHP is Omega(n), so no constant w suffices for (R).)

### 5.3 Tseitin on random 4-regular graphs (confirms Theorem 3b)
|V| = 8, 12, 16, 24, 32 (16 to 64 edge variables, 64 to 256 clauses): LPX(3) refutes in round 0 by rule (G) in <= 0.02 s; the extractor finds exactly |V| vertex parities, Gaussian elimination reduces them to |V| - 1 independent rows plus the inconsistency 0 = 1. Width-3 resolution saturation alone never refutes.

### 5.4 Random 3-CNF: locally implied parities (confirms Theorem D)
For n = 30, 60, 100 at m/n = 5 (three instances each), the number of nontrivial affine constraints implied by any <= 6-variable window of the axioms is **0 in all nine instances**, as Theorem D predicts.

### 5.5 Random 3-CNF: what LPX(w) does at small n (`random_out.txt`, `width_out.txt`)
For n = 20, 30, 40 and m/n = 4.3, 5, 6 (five instances each; ground truth by a Python DPLL), every unsatisfiable instance was refuted by **rule (R) alone** with w = 2 or 3; rules (G) and (C) never fired. Minimal saturation width at m/n = 5: n = 16: {2,2,2,3}; n = 20..32: 3 in all 16 instances. This is the *pre-asymptotic* regime: at n = 32 and m = 160 there are hundreds of clause pairs sharing two variables, boundary expansion fails completely, and the constant c eps n of Theorem 4 is below 3. **These small-n data cannot show, and should not be read as showing, the asymptotic linear growth of refutation width; they only show that at these sizes the instances are easy for every engine.**

### 5.6 Random 3-CNF: onset of the width barrier (`scaling_out.txt`, partial; run still in progress)
m/n = 5, width-3 saturation (clause cap 300,000, 240 s limit per instance):
* n = 40: refuted in 5/5 instances (closures of 68k-82k clauses, ~19 s each);
* n = 60: refuted in 2/5 (closures of 250k-280k clauses), and in 3/5 the saturation reached a **fixpoint of only 600-840 clauses without the empty clause**, which is a proof that those instances have no width-3 resolution refutation at all;
* n = 40, width 4: all four attempted instances hit the 240 s limit at 170k-270k clauses (undecided; pure-Python saturation is too slow for width 4 at this size).
Larger n (80..320) had not been reached when the run was stopped. The direction of the data (universal width-3 refutation at n = 40, majority failure at n = 60 at the same density) is consistent with the required width growing with n, but with two data points no growth rate can be inferred. Caveat: at m/n = 5 and n = 60 the first-moment bound gives E[#solutions] = 2^{2.2}, so some of these instances may be satisfiable; the fixpoints prove only that the width-3 engine cannot decide them, not that they are unsatisfiable.

### 5.7 Random 3-CNF: invariants predicted by Lemmas R, G, C-LP (`instrument_out.txt`, partial)
On the two n = 60, m/n = 5 instances whose width-3 closure reached a fixpoint: units = 0 (Lemma C(iii)); parities implied by any 6-variable window of the closure = 0 (Lemma G); cliques of size >= 3 in the conflict graph = 0 and the LP with all closure clauses is feasible (Lemma C-LP), so LPX(3) as a whole does not refute them. One instance had a single derived 2-clause not arising from a pair of axioms sharing all three variables; this is the O(1/n) event of Lemma C-LP (a small set of >= 3 clauses with boundary <= 2), which at n = 60 is not negligible and is exactly why the asymptotic statement needs n large. The planned runs at n = 80..200 and m/n = 6, 8 (where 2^n (7/8)^m < 1 certifies unsatisfiability) had not completed.

### 5.8 Summary of observations
Every computational observation agrees with the theorems: the two engineered engines (G) and (C) do exactly what Theorem 3 says on PHP and Tseitin, and on random 3-CNF they find nothing at all (zero parities, feasible LP, no cliques), leaving only width-w resolution, which begins to fail between n = 40 and n = 60 at density 5. No observation suggests any hidden strength of LPX(w) on expanding instances, and none was expected.

---

## 6. Honest assessment and the most promising next step

### 6.1 What, if anything, is new

* The procedure LPX(w) is a natural hybrid; variants of it exist in practice (CDCL + Gaussian elimination in CryptoMiniSat; LP/clique cuts in pseudo-Boolean solvers). Theorem 3 (PHP and bounded-degree Tseitin are refuted in one round) is easy and almost certainly known in substance.
* Theorem D ("no locally implied parities in boundary-expanding 3-CNF") and the way it decouples the parity engine from the locality argument are, as far as I know, not stated in the literature in this form, but they are routine given Ben-Sasson-Wigderson's technique and the "closure" ideas of Efremenko-Garlík-Itsykson. I would not call them new results; at most a tidy formulation.
* Theorem S is a semantic restatement of the width/pebble-game lower bound (Atserias-Dalmau 2008) covering arbitrary bounded-support lines and bounded fan-in; I believe this is folklore.
* Theorem 4 is new only in the trivial sense that nobody has analysed this particular procedure. Its proof is an assembly of known tools.
* Nothing here constitutes progress toward P = NP, and nothing here should be cited as evidence for it. If anything, the exercise sharpens the case *against* naive algorithmic approaches: every polynomial-time engine with a transparent certificate dies on the same instance family, each for a reason that is now a theorem.

### 6.2 Where I would push next (as research, not as a route to P = NP)

1. **Random 3-CNF in dag-like Res(+).** This is the weakest system for which the question "does random 3-CNF have polynomial-size refutations?" is open. Theorem D says implied parities are useless, so any short Res(+) refutation would have to exploit parity *branching* (case splits on linear forms), which the 2024-2025 regular and bounded-depth lower bounds (Efremenko-Garlík-Itsykson; Alekseev-Itsykson; Efremenko-Itsykson) suggest is hopeless but do not prove for dag-like proofs. A dag-like lower bound here would extend the barrier of Section 4.3 by one notch; an upper bound would be a sensation.
2. **Random 3-CNF in depth-3 Frege / cutting planes for k = 3.** Same dichotomy. The multi-switching-lemma technology (Håstad-Risse 2023/2025) is the tool to try for depth-3 Frege; the k = 3 case of Fleming-Pankratov-Pitassi-Robere/Hrubeš-Pudlák is open because the lifting gadgets need large k.
3. **Non-local extension rules.** Theorem S shows that any extension-variable scheme must introduce names for functions of Omega(n) variables. A principled polynomial-time rule for choosing such functions (e.g. names for the outputs of a small *circuit* computing a global statistic of the current clause database, as in Cook's 1976 ER proof of PHP) is the only concrete algorithmic direction that none of the theorems in this document exclude. I have no proposal for how to choose the circuits, and the non-automatizability of Extended Frege under RSA (Krajíček-Pudlák 1998) is the obvious obstacle.
4. **Computationally**, extend `scaling.py` to measure how the minimal refutation width of random 3-CNF at density 5 grows with n for n up to ~500 using a compiled width-bounded saturation; the Theorem predicts linear growth, and the data in Section 5 are consistent with growth but too small to see the slope.

### 6.3 Final statement

The attempt fails at Conjecture H; the counterexample family is random 3-CNF at constant density; the failure is proved, not conjectured. The missing lemma (Lemma M) is the existence of polynomial-time-findable certificates for unsatisfiable random 3-CNF, which is the negation of Feige's hypothesis. Every certificate format for which lower-bound technology exists is proved too weak; every format not proved too weak is one in which proof search is known to be NP-hard or to break cryptography. I found no way around this, and I do not believe there is one accessible with current tools.
