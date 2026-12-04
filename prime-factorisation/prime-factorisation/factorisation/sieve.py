"""Sieve of Eratosthenes up to sqrt(n), then divide by those primes only.

Cost: O(sqrt(n) log log n) to build the sieve, then O(sqrt(n) / log n)
divisions. Faster per candidate than trial division, but it needs
sqrt(n) bytes of memory, so it is capped at SIEVE_LIMIT.
"""

import math

SIEVE_LIMIT = 2 * 10**8  # ~200 MB; n up to about 4 * 10**16


def primes_up_to(limit):
    if limit < 2:
        return []
    is_prime = bytearray([1]) * (limit + 1)
    is_prime[0] = is_prime[1] = 0
    for p in range(2, math.isqrt(limit) + 1):
        if is_prime[p]:
            # cross off p*p, p*p + p, ... in one slice assignment
            is_prime[p * p :: p] = bytes(len(range(p * p, limit + 1, p)))
    return [i for i, flag in enumerate(is_prime) if flag]


def factorise(n):
    limit = math.isqrt(n)
    if limit > SIEVE_LIMIT:
        raise MemoryError(f"sieve up to {limit:,} would need too much memory")
    factors = []
    for p in primes_up_to(limit):
        if p * p > n:
            break
        while n % p == 0:
            factors.append(p)
            n //= p
    if n > 1:
        factors.append(n)
    return factors
