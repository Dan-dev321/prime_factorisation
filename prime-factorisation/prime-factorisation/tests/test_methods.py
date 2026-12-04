"""Check every registered method gives correct factorisations.

Run with:  python -m pytest
"""

import math
import random

import pytest

from factorisation import METHODS
from factorisation.pollard_rho import factorise as rho, is_prime


def is_prime_slow(n):
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))


def check(factors, n):
    assert factors == sorted(factors), "factors should be in ascending order"
    assert math.prod(factors) == n, "factors should multiply back to n"
    assert all(is_prime_slow(p) for p in factors), "every factor should be prime"


EDGE_CASES = [1, 2, 3, 4, 8, 9, 25, 49, 97, 360, 1024, 2 * 3 * 5 * 7 * 11 * 13, 9973, 9973 * 2, 997 * 997]


@pytest.mark.parametrize("name", METHODS)
@pytest.mark.parametrize("n", EDGE_CASES)
def test_edge_cases(name, n):
    check(METHODS[name](n), n)


@pytest.mark.parametrize("name", METHODS)
def test_all_methods_agree_up_to_3000(name):
    for n in range(1, 3000):
        assert METHODS[name](n) == rho(n), f"{name} disagrees with pollard_rho at n={n}"


def test_is_prime_matches_slow_check():
    for n in range(-5, 20_000):
        assert is_prime(n) == is_prime_slow(n), n


def test_known_carmichael_numbers_are_composite():
    # These fool the simpler Fermat test, but not Miller-Rabin
    for n in (561, 1105, 1729, 2465, 2821, 6601, 8911, 3215031751):
        assert not is_prime(n)


def test_pollard_rho_large_semiprimes():
    # Two 12-digit primes: far too slow for trial division, quick for rho
    p, q = 100_000_000_003, 999_999_999_989
    assert is_prime(p) and is_prime(q)
    assert rho(p * q) == [p, q]


def test_pollard_rho_random_products():
    rng = random.Random(0)
    for _ in range(50):
        parts = sorted(rng.choice([2, 3, 7, 101, 65537, 1_000_003, 998_244_353]) for _ in range(rng.randint(1, 5)))
        assert rho(math.prod(parts)) == parts
