"""
LPX(w): a polynomial-time *incomplete* refutation procedure combining
  (R) bounded-width resolution closure (width <= w),
  (G) local parity extraction (affine GF(2) constraints implied by small
      clause groups) + global Gaussian elimination over GF(2),
  (C) LP relaxation of the clause database with greedy clique cuts from
      the 2-clause conflict graph.
Everything derived is sound.  The purpose of this file is to test, honestly,
on which instance families the procedure refutes and on which it does not.

Run with:  python3 -I lpx.py
"""
import itertools, random, sys, time
from collections import defaultdict

import numpy as np
from scipy.optimize import linprog

# ---------------------------------------------------------------- CNF utils
def lit_var(l): return abs(l)

def is_taut(c):
    return any(-l in c for l in c)

def resolve(c1, c2, v):
    r = (c1 - {v, -v}) | (c2 - {v, -v})
    return frozenset(r)

# ------------------------------------------------------------- generators
def random_3cnf(n, m, rng):
    cl = set()
    while len(cl) < m:
        vs = rng.sample(range(1, n + 1), 3)
        c = frozenset(v if rng.random() < 0.5 else -v for v in vs)
        cl.add(c)
    return n, list(cl)

def php(pigeons, holes):
    # variable x_{i,j} = (i-1)*holes + j, i in [1..pigeons], j in [1..holes]
    def x(i, j): return (i - 1) * holes + j
    cl = []
    for i in range(1, pigeons + 1):
        cl.append(frozenset(x(i, j) for j in range(1, holes + 1)))
    for j in range(1, holes + 1):
        for i1 in range(1, pigeons + 1):
            for i2 in range(i1 + 1, pigeons + 1):
                cl.append(frozenset({-x(i1, j), -x(i2, j)}))
    return pigeons * holes, cl

def random_regular_graph(nv, d, rng):
    # simple pairing-model with rejection; fine for small sizes
    while True:
        pts = [v for v in range(nv) for _ in range(d)]
        rng.shuffle(pts)
        edges = set()
        ok = True
        for a, b in zip(pts[::2], pts[1::2]):
            if a == b or (min(a, b), max(a, b)) in edges:
                ok = False; break
            edges.add((min(a, b), max(a, b)))
        if ok:
            return sorted(edges)

def tseitin(nv, edges, rng):
    # one variable per edge; vertex v constraint: XOR of incident edges = charge(v);
    # charges sum to 1 mod 2 => unsatisfiable.
    inc = defaultdict(list)
    for idx, (a, b) in enumerate(edges):
        inc[a].append(idx + 1); inc[b].append(idx + 1)
    charges = [0] * nv
    charges[rng.randrange(nv)] = 1
    cl = []
    for v in range(nv):
        es = inc[v]
        d = len(es)
        for bits in itertools.product([0, 1], repeat=d):
            # forbid assignments with parity != charge
            if sum(bits) % 2 != charges[v]:
                cl.append(frozenset((-e if b else e) for e, b in zip(es, bits)))
    return len(edges), cl

# ---------------------------------------------------------- DPLL (ground truth)
def dpll_sat(n, clauses):
    clauses = [set(c) for c in clauses]
    sys.setrecursionlimit(10000)
    def unit_prop(cls, assign):
        changed = True
        while changed:
            changed = False
            new = []
            for c in cls:
                if any(l in assign for l in c):
                    continue
                rem = [l for l in c if -l not in assign]
                if not rem:
                    return None
                if len(rem) == 1:
                    assign.add(rem[0]); changed = True
                new.append(c)
            cls = new
        return cls
    def rec(cls, assign):
        cls = unit_prop(cls, assign)
        if cls is None: return False
        if not cls: return True
        # pick most frequent literal
        cnt = defaultdict(int)
        for c in cls:
            for l in c:
                if -l not in assign: cnt[l] += 1
        l = max(cnt, key=cnt.get)
        return rec([set(c) for c in cls], assign | {l}) or rec([set(c) for c in cls], assign | {-l})
    return rec(clauses, set())

# --------------------------------------------------------------- component R
LAST_STATUS = "fixpoint"

def width_closure(clauses, w, max_clauses=400000, max_seconds=None):
    """Saturate under resolution with resolvent width <= w.  Returns (db, refuted).
    Sets module global LAST_STATUS to 'fixpoint', 'refuted', 'cap' or 'timeout'."""
    global LAST_STATUS
    LAST_STATUS = "fixpoint"
    t_start = time.time()
    db = set(c for c in clauses if len(c) <= w) | set(c for c in clauses)  # keep axioms even if wider
    occ = defaultdict(set)
    for c in db:
        for l in c: occ[l].add(c)
    queue = list(db)
    while queue:
        c = queue.pop()
        for l in list(c):
            for d in list(occ[-l]):
                r = resolve(c, d, lit_var(l))
                if len(r) > w or is_taut(r) or r in db:
                    continue
                if not r:
                    LAST_STATUS = "refuted"
                    return db, True
                db.add(r)
                for x in r: occ[x].add(r)
                queue.append(r)
                if len(db) > max_clauses:
                    LAST_STATUS = "cap"
                    return db, False
        if max_seconds is not None and time.time() - t_start > max_seconds:
            LAST_STATUS = "timeout"
            return db, False
    return db, False

# --------------------------------------------------------------- component G
def implied_affine(vars_, sat_assignments):
    """Return list of (support-set, rhs) affine constraints over GF(2) satisfied by
    every assignment in sat_assignments (as dicts var->0/1).  Nontrivial ones only."""
    if not sat_assignments:
        return [(frozenset(), 1)]  # 0 = 1 : contradiction
    k = len(vars_)
    a0 = np.array([sat_assignments[0][v] for v in vars_], dtype=np.uint8)
    diffs = np.array([[a[v] for v in vars_] for a in sat_assignments[1:]], dtype=np.uint8) ^ a0
    # null space over GF(2) of the difference vectors: vectors c with c.d = 0 for all d
    # compute via row reduction of diffs
    rows = [int(''.join(map(str, d)), 2) for d in diffs] if len(diffs) else []
    basis = []
    for r in rows:
        for b in basis:
            r = min(r, r ^ b)
        if r:
            basis.append(r)
    # reduce to find pivot columns
    piv = {}
    basis.sort(reverse=True)
    red = []
    for b in basis:
        for (p, rb) in red:
            if b >> p & 1: b ^= rb
        if b == 0: continue
        p = b.bit_length() - 1
        # eliminate p from existing
        red = [(q, rb ^ b if (rb >> p & 1) else rb) for (q, rb) in red]
        red.append((p, b))
    pivots = {p for p, _ in red}
    free = [j for j in range(k) if j not in pivots]
    out = []
    for f in free:
        # constraint vector c: c_f = 1, c_p = (rb_f) for pivot rows
        c = 1 << f
        for p, rb in red:
            if rb >> f & 1: c |= 1 << p
        supp = frozenset(vars_[k - 1 - j] for j in range(k) if c >> j & 1)
        rhs = sum(a0[k - 1 - j] for j in range(k) if c >> j & 1) % 2
        out.append((supp, int(rhs)))
    return out

def local_parities(clauses, max_vars=6, pair_windows=True):
    """Windows: T = vars(C) for every clause C, and T = vars(C) u vars(D) for
    overlapping pairs C, D, restricted to |T| <= max_vars.  For each window T the
    local formula is F|T = {E in DB : vars(E) subset of T}; brute-force its
    solutions and return every nontrivial affine GF(2) constraint they satisfy.
    (This is a bounded-width 'local consistency' notion: everything derived is
    implied by at most |F|T| clauses living on <= max_vars variables.)"""
    clauses = list(clauses)
    occ = defaultdict(set)
    varsets = [frozenset(lit_var(l) for l in c) for c in clauses]
    for i, vs in enumerate(varsets):
        for v in vs: occ[v].add(i)
    windows = set()
    for i, vs in enumerate(varsets):
        if len(vs) <= max_vars: windows.add(vs)
        if pair_windows and len(vs) < max_vars:
            nb = set()
            for v in vs: nb |= occ[v]
            for j in nb:
                if j == i: continue
                T = vs | varsets[j]
                if len(T) <= max_vars: windows.add(T)
    # index clauses by window: clause E belongs to window T iff vars(E) subset T
    found = set()
    for T in windows:
        Tl = sorted(T)
        cand = set()
        for v in Tl: cand |= occ[v]
        cls = [clauses[i] for i in cand if varsets[i] <= T]
        if len(cls) < 2: continue
        sats = []
        for bits in itertools.product([0, 1], repeat=len(Tl)):
            a = dict(zip(Tl, bits))
            if all(any((a[lit_var(l)] == (1 if l > 0 else 0)) for l in c) for c in cls):
                sats.append(a)
        for supp, rhs in implied_affine(Tl, sats):
            found.add((supp, rhs))
    return found

def gauss_gf2(parities, nvars):
    """parities: iterable of (support frozenset, rhs). Returns (inconsistent, reduced list)."""
    rows = []
    for supp, rhs in parities:
        v = 0
        for x in supp: v |= 1 << x
        rows.append((v, rhs))
    red = []  # list of (pivot, vec, rhs)
    for v, r in rows:
        for p, pv, pr in red:
            if v >> p & 1: v ^= pv; r ^= pr
        if v == 0:
            if r == 1: return True, red
            continue
        p = v.bit_length() - 1
        red = [(q, qv ^ v if (qv >> p & 1) else qv, qr ^ r if (qv >> p & 1) else qr) for q, qv, qr in red]
        red.append((p, v, r))
    return False, red

def parities_to_clauses(red, w):
    """Turn reduced parity rows of support <= w into clauses."""
    out = set()
    for p, v, r in red:
        supp = [i for i in range(v.bit_length()) if v >> i & 1]
        if len(supp) > w: continue
        for bits in itertools.product([0, 1], repeat=len(supp)):
            if sum(bits) % 2 != r:
                out.add(frozenset((-x if b else x) for x, b in zip(supp, bits)))
    return out

# --------------------------------------------------------------- component C
def greedy_cliques(two_clauses):
    """Conflict graph on literals: 2-clause (a v b) means (-a) and (-b) conflict
    i.e. the literals -a, -b cannot both be true.  Return maximal cliques (greedy)."""
    adj = defaultdict(set)
    for c in two_clauses:
        a, b = tuple(c)
        adj[-a].add(-b); adj[-b].add(-a)
    cliques = set()
    for s in list(adj):
        K = {s}
        cand = set(adj[s])
        while cand:
            t = max(cand, key=lambda t: len(adj[t] & cand))
            K.add(t); cand &= adj[t]
        if len(K) >= 3: cliques.add(frozenset(K))
    return cliques

def lp_refutes(n, clauses, cliques):
    A = []; b = []
    for c in clauses:
        if not c: return True
        row = np.zeros(n); const = 0
        for l in c:
            if l > 0: row[l - 1] -= 1
            else: row[-l - 1] += 1; const -= 1
        # sum_{pos} x + sum_{neg} (1-x) >= 1  ->  -sum_pos x + sum_neg x <= |neg| - 1
        A.append(row); b.append(-1 - const)
    for K in cliques:
        row = np.zeros(n); const = 0
        for l in K:
            if l > 0: row[l - 1] += 1
            else: row[-l - 1] -= 1; const += 1
        # sum of literals <= 1
        A.append(row); b.append(1 - const)
    res = linprog(np.zeros(n), A_ub=np.array(A), b_ub=np.array(b), bounds=[(0, 1)] * n, method="highs")
    return res.status == 2  # infeasible

# ----------------------------------------------------------------- driver
def LPX(n, clauses, w, rounds=6, verbose=False):
    db = set(clauses)
    log = []
    for rd in range(rounds):
        before = len(db)
        db, ref = width_closure(db, w)
        if ref: return "R", rd, log
        pars = local_parities(db if len(db) < 20000 else clauses, max_vars=6)
        inc, red = gauss_gf2(pars, n + 1)
        log.append((rd, len(db), len(pars), len(red)))
        if inc: return "G", rd, log
        newc = parities_to_clauses(red, w) - db
        two = [c for c in db if len(c) == 2]
        cl = greedy_cliques(two)
        if lp_refutes(n, db, cl): return "C", rd, log
        db |= newc
        if len(db) == before and not newc:
            break
    return None, rounds, log

if __name__ == "__main__":
    rng = random.Random(1)
    n, cl = php(5, 4)
    print("PHP(5,4):", LPX(n, cl, 3))
