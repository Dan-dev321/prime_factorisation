"""Miller-Rabin primality test + Pollard's rho (Brent's variant).

1. Strip small prime factors by trial division.
2. If what is left is prime (Miller-Rabin), stop.
3. Otherwise Pollard's rho finds *some* factor d; split into d and n // d
   and repeat on both.

Pollard's rho finds a prime factor p in about O(sqrt p) steps (birthday
paradox on the sequence x -> x^2 + c mod n). The smallest factor is at most
sqrt(n), so the expected cost is about O(n^(1/4)). Hardest case: n = p * q
with p and q the same size. Primes are cheap: Miller-Rabin is O(log^3 n).
"""

import math
import random

_SMALL_PRIMES = [p for p in range(2, 1000) if all(p % q for q in range(2, math.isqrt(p) + 1))]

# With these bases Miller-Rabin is deterministic (never wrong) for
# n < 3,317,044,064,679,887,385,961,981. Above that we add random bases,
# making the chance of a wrong answer below 4^-40.
_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
_MR_DETERMINISTIC_LIMIT = 3_317_044_064_679_887_385_961_981


def is_prime(n):
    if n < 2:
        return False
    for p in _MR_BASES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0  # write n - 1 = d * 2^s with d odd
    while d % 2 == 0:
        d //= 2
        s += 1
    bases = list(_MR_BASES)
    if n >= _MR_DETERMINISTIC_LIMIT:
        bases += [random.randrange(2, n - 1) for _ in range(40)]
    for a in bases:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False  # a is a witness that n is composite
    return True


def _find_factor(n):
    """Return a non-trivial factor of composite n (Brent's cycle finding)."""
    if n % 2 == 0:
        return 2
    while True:  # each pass tries a new random polynomial x^2 + c
        y, c, m = random.randrange(1, n), random.randrange(1, n), 128
        g = r = q = 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                # multiply many |x - y| together and take one gcd per batch
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = math.gcd(q, n)
                k += m
            r *= 2
        if g == n:  # batch overshot: step back one at a time
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = math.gcd(abs(x - ys), n)
        if g != n:
            return g


def factorise(n):
    factors = []
    for p in _SMALL_PRIMES:
        if p * p > n:
            break
        while n % p == 0:
            factors.append(p)
            n //= p
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if is_prime(m):
            factors.append(m)
        else:
            d = _find_factor(m)
            stack += [d, m // d]
    return sorted(factors)
