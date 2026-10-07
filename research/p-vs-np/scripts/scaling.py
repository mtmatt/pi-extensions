"""Does width-w resolution saturation keep refuting random 3-CNF (m/n = 5, 6) as n grows?
Theory (Chvatal-Szemeredi 1988, Ben-Sasson-Wigderson 2001): required width is Omega(n), so for
fixed w the refutation rate must drop to 0.  Status per trial: R = refuted, fixpoint = saturated
without refutation (a proof that no width-w refutation exists), cap/timeout = undecided."""
import random, sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-pi-config/020fbb34-54e8-59a5-b28a-ddef9016e7fe/scratchpad")
import lpx
from lpx import *

rng = random.Random(77)
for ratio in (5.0, 6.0):
    for n in (40, 60, 80, 100, 130, 160, 200, 260, 320):
        for w in (3, 4):
            if w == 4 and n > 60: continue
            res = []
            t0 = time.time()
            for t in range(5):
                nv, cl = random_3cnf(n, int(ratio * n), rng)
                db, ref = width_closure(cl, w, max_clauses=300_000, max_seconds=240)
                res.append(lpx.LAST_STATUS + f"({len(db)})")
                if time.time() - t0 > 900: break
            print(f"m/n={ratio} n={n} w={w}: {res}  ({time.time()-t0:.0f}s)", flush=True)
