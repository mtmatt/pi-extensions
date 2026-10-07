# Experiment 2: how many in-range predecessors does the lex-first non-output have?
# This is the number of preimage certificates an honest S2P/P^NP prover would need to
# precommit to certify "f* is the lex-first non-output" against an arbitrary cheater.
import random
random.seed(2)
def lexfirst_predecessors(rng, n):
    y = 0
    while y in rng: y += 1
    return y  # number of predecessors (all are in range)
for n in [6, 8, 10, 12, 14]:
    # random C
    vals = []
    for _ in range(100):
        rng = set(random.randrange(2**(n+1)) for _ in range(2**n))
        vals.append(lexfirst_predecessors(rng, n))
    # structured C(x) = (0,x): range = {0..2^n-1}
    rng_s = set(range(2**n))
    s = lexfirst_predecessors(rng_s, n)
    # structured C(x) = (0, pi(x)) for a random permutation pi: same range, but preimages 'hard'
    print(f"n={n:2d}: random C: mean predecessors {sum(vals)/len(vals):.2f}, max {max(vals)}; structured C(x)=(0,x): {s} = 2^{n}")
