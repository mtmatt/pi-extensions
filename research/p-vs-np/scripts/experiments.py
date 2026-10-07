import random, time, sys, itertools
sys.path.insert(0, "/tmp/claude-0/-home-user-pi-config/020fbb34-54e8-59a5-b28a-ddef9016e7fe/scratchpad")
from lpx import *

def sanity():
    # x xor y = 1 from {x v y, -x v -y}
    cl = [frozenset({1, 2}), frozenset({-1, -2})]
    print("sanity parities:", local_parities(cl))
    # 3-XOR: x+y+z = 1 encoded by 4 clauses
    cl = [frozenset({1, 2, 3}), frozenset({1, -2, -3}), frozenset({-1, 2, -3}), frozenset({-1, -2, 3})]
    print("sanity 3xor:", local_parities(cl))
    # a single 3-clause implies no parity
    print("sanity single clause:", local_parities([frozenset({1, 2, 3})]))

def exp_php():
    print("\n=== PHP_n^{n+1} ===")
    for n in range(3, 9):
        nv, cl = php(n + 1, n)
        for w in (2, 3, 4):
            t = time.time(); res = LPX(nv, cl, w); dt = time.time() - t
            # pure width-closure alone?
            _, rref = width_closure(cl, w)
            print(f"n={n} vars={nv} w={w}: LPX -> {res[0]} (round {res[1]}), pure width-{w} resolution refutes: {rref}, {dt:.2f}s")
            if res[0] is not None: break

def exp_tseitin():
    print("\n=== Tseitin on random 4-regular graphs (odd charge) ===")
    rng = random.Random(7)
    for nv in (8, 12, 16, 24, 32):
        edges = random_regular_graph(nv, 4, rng)
        n, cl = tseitin(nv, edges, rng)
        for w in (3, 4):
            t = time.time(); res = LPX(n, cl, w); dt = time.time() - t
            _, rref = width_closure(cl, w)
            print(f"V={nv} E={n} clauses={len(cl)} w={w}: LPX -> {res[0]} (round {res[1]}) log={res[2][:1]}, pure width-{w} res: {rref}, {dt:.2f}s")
            if res[0] is not None: break

def exp_random(n_list=(20, 30, 40), ratios=(4.3, 5.0, 6.0), trials=5, wmax=4):
    print("\n=== random 3-CNF ===")
    rng = random.Random(123)
    for n in n_list:
        for r in ratios:
            m = int(round(r * n))
            stats = []
            for t in range(trials):
                nv, cl = random_3cnf(n, m, rng)
                sat = dpll_sat(nv, cl)
                if sat:
                    stats.append(("SAT", None, None)); continue
                res = None
                for w in range(2, wmax + 1):
                    t0 = time.time(); res = LPX(nv, cl, w, rounds=4); dt = time.time() - t0
                    if res[0] is not None:
                        break
                npar = res[2][0][2] if res[2] else -1
                stats.append(("UNSAT", res[0], w if res[0] else None, npar))
            print(f"n={n} m/n={r}: " + "; ".join(str(s) for s in stats))

def exp_min_width(n_list=(16, 20, 24, 28, 32), ratio=5.0, trials=4, wmax=7):
    print("\n=== minimum resolution refutation width (saturation) on UNSAT random 3-CNF, m/n=%.1f ===" % ratio)
    rng = random.Random(99)
    for n in n_list:
        ws = []
        for t in range(trials):
            m = int(round(ratio * n))
            while True:
                nv, cl = random_3cnf(n, m, rng)
                if not dpll_sat(nv, cl): break
            found = None
            for w in range(2, wmax + 1):
                t0 = time.time()
                db, ref = width_closure(cl, w, max_clauses=3_000_000)
                if ref: found = w; break
                if time.time() - t0 > 120: found = f">{w}(timeout)"; break
            ws.append(found if found else f">{wmax}")
        print(f"n={n}: min widths = {ws}")

def exp_local_parity_count(n_list=(30, 60, 100), ratio=5.0, trials=3):
    print("\n=== number of nontrivial affine constraints implied by <=3-clause groups in random 3-CNF ===")
    rng = random.Random(5)
    for n in n_list:
        out = []
        for t in range(trials):
            nv, cl = random_3cnf(n, int(ratio * n), rng)
            p = local_parities(cl)
            out.append(len(p))
        print(f"n={n}: counts = {out}")

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "sanity"): sanity()
    if which in ("all", "php"): exp_php()
    if which in ("all", "tseitin"): exp_tseitin()
    if which in ("all", "random"): exp_random()
    if which in ("all", "parity"): exp_local_parity_count()
    if which in ("all", "width"): exp_min_width()
