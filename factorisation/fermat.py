"""Fermat's method: write n = a^2 - b^2 = (a - b)(a + b).

Start at a = ceil(sqrt(n)) and step a up until a^2 - n is a perfect square b^2.
Very fast when n = p * q with p and q close together; very slow when they are far apart.
"""

import math

from .pollard_rho import is_prime


def _split(n):
    """Return a non-trivial factor of an odd composite n."""
    a = math.isqrt(n)
    if a * a < n:
        a += 1
    while True:
        b2 = a * a - n
        b = math.isqrt(b2)
        if b * b == b2:
            return a - b
        a += 1


def factorise(n):
    factors = []
    while n % 2 == 0:
        factors.append(2)
        n //= 2
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if is_prime(m):
            factors.append(m)
        else:
            d = _split(m)
            stack += [d, m // d]
    return sorted(factors)