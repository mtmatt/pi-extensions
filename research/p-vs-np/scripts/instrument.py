import random, sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-pi-config/020fbb34-54e8-59a5-b28a-ddef9016e7fe/scratchpad")
import lpx
from lpx import *

# Predicted invariants on random 3-CNF (constant density, w constant, n large):
#  (I1) width-w closure contains no unit clause;
#  (I2) every derived 2-clause comes from a pair of axioms sharing all 3 variables;
#  (I3) no clique of size >= 3 in the 2-clause conflict graph;
#  (I4) no nontrivial parity is implied by any 6-variable window of the closure;
#  (I5) hence the all-1/2 point satisfies the LP (LP not infeasible).
# For closures that refute (small n) only the status is reported.
# P(sat) <= 2^n (7/8)^m is printed so the reader can see which instances are certainly UNSAT.
rng = random.Random(2024)
w = 3
for n in (60, 80, 100, 150, 200):
    for ratio in (5.0, 6.0, 8.0):
        m = int(ratio * n)
        for trial in range(2):
            nv, cl = random_3cnf(n, m, rng)
            t = time.time()
            db, ref = width_closure(cl, w, max_clauses=300_000, max_seconds=240)
            st = lpx.LAST_STATUS
            fm = n * 1.0 + m * (-0.19264508)  # log2 of first-moment bound 2^n (7/8)^m
            if st != "fixpoint":
                print(f"n={n} m/n={ratio} trial={trial}: status={st} |closure|={len(db)} log2 E[#sol]={fm:.1f} ({time.time()-t:.0f}s)", flush=True)
                continue
            units = [c for c in db if len(c) == 1]
            twos = [c for c in db if len(c) == 2]
            axioms = set(cl)
            def from_pair(c):
                a, b = tuple(c)
                for x in axioms:
                    if a in x and b in x and len(x) == 3:
                        (z,) = tuple(x - {a, b})
                        if frozenset({a, b, -z}) in axioms: return True
                return False
            i2 = all(from_pair(c) for c in twos)
            cliques = greedy_cliques(twos)
            pars = local_parities(db, max_vars=6)
            lp = lp_refutes(nv, db, cliques)
            print(f"n={n} m/n={ratio} trial={trial}: status=fixpoint |closure|={len(db)} units={len(units)} "
                  f"2-clauses={len(twos)} all-from-3-shared-pairs={i2} cliques>=3: {len(cliques)} parities={len(pars)} "
                  f"LP-infeasible={lp} log2 E[#sol]={fm:.1f} ({time.time()-t:.0f}s)", flush=True)
