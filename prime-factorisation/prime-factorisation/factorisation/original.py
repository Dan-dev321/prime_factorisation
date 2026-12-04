"""Original method: generate primes one at a time and divide each out of n.

Each new prime is found by testing candidates against *every* prime found so
far (no square-root cutoff), and primes are generated all the way up to the
largest prime factor of n.

Cost: about P^2 / (2 ln^2 P) divisions, where P is the largest prime factor.
Worst case (n prime): O(n^2 / log^2 n).

Kept as close as possible to the first version so it can be benchmarked.
Only two changes:
  - wrapped in a function with no global state, so every call starts fresh
  - integer division (//) instead of /, which gave wrong answers above ~2**53
"""


def _next_prime(candidate, primes):
    """Return the smallest prime >= candidate and append it to primes."""
    while True:
        for p in primes:
            if candidate % p == 0:
                candidate += 1
                break
        else:  # no prime divided it, so it is prime
            primes.append(candidate)
            return candidate


def factorise(n):
    primes = [2]
    p = 2
    factors = []
    while n > 1:
        while n % p == 0:
            factors.append(p)
            n //= p
        if n == 1:
            break
        p = _next_prime(p + 1, primes)
    return factors
