# Experiment 1: Range avoidance for C:{0,1}^n -> {0,1}^{n+1} by prefix-interval halving
# using (1 +/- eps)-approximate counts of "live" prefixes, with ADVERSARIAL estimate noise.
# Claim to test: with eps <= 1/(2n+2) the procedure always ends at a dead prefix (a non-output).
# Also probe how large eps can be before an adversarial C breaks the invariant.
import random, sys, math

def live_count(rng_set, lo, hi):
    # number of distinct range elements in [lo,hi]
    return sum(1 for y in rng_set if lo <= y <= hi)

def halving(rng_set, n, eps, adversary):
    lo, hi = 0, 2**(n+1)-1
    while lo < hi:
        mid = (lo+hi)//2
        L1 = live_count(rng_set, lo, mid)
        L2 = live_count(rng_set, mid+1, hi)
        # adversarial noise: push estimates to make the wrong choice if possible
        # worst case: inflate the smaller true count, deflate the larger
        if adversary:
            if L1 <= L2:
                e1, e2 = L1*(1+eps), L2*(1-eps)
            else:
                e1, e2 = L1*(1-eps), L2*(1+eps)
        else:
            e1 = L1*(1+random.uniform(-eps,eps)); e2 = L2*(1+random.uniform(-eps,eps))
        if e1 <= e2:
            hi = mid
        else:
            lo = mid+1
    return lo, (lo not in rng_set)

def run(n, trials, eps, adversary, structured):
    fails = 0
    for _ in range(trials):
        if structured:
            # C(x) = (0,x) shifted: range = all strings with top bit 0 except a few, plus some with top bit 1
            # adversarial-ish: pack range so that counts in halves are nearly equal at many levels
            rng = set()
            for x in range(2**n):
                rng.add(x if x < 2**n - 1 else 2**n + random.randrange(2**n))
        else:
            rng = set(random.randrange(2**(n+1)) for _ in range(2**n))
        out, ok = halving(rng, n, eps, adversary)
        if not ok: fails += 1
    return fails

random.seed(1)
for n in [6, 8, 10, 12]:
    eps_safe = 1.0/(2*n+2)
    for eps in [eps_safe, math.log(2)/(n+1), 1.5*math.log(2)/(n+1), 3.0/(n+1)]:
        f_rand = run(n, 200, eps, True, False)
        f_struct = run(n, 200, eps, True, True)
        print(f"n={n:2d} eps={eps:.4f} (safe={eps_safe:.4f}) failures: random C {f_rand}/200, structured C {f_struct}/200")
