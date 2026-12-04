"""Trial division up to the square root of what is left of n.

Dividing by composite d is harmless: by the time d is reached its prime
factors have already been divided out, so n % d can never be 0.

Cost: O(sqrt(p2)) divisions, where p2 is the second-largest prime factor
(the loop stops once d*d exceeds what is left). Worst case (n prime): O(sqrt n).
"""


def trial_division(n):
    """Try 2, then every odd number."""
    factors = []
    while n % 2 == 0:
        factors.append(2)
        n //= 2
    d = 3
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 4
    if n > 1:  # nothing <= sqrt(n) divides it, so it is prime
        factors.append(n)
    return factors


def wheel(n):
    """Try 2 and 3, then only numbers of the form 6k - 1 and 6k + 1.

    Every prime > 3 is 6k +/- 1, so this skips a third of the odd candidates.
    Same O(sqrt n) as trial_division, smaller constant.
    """
    factors = []
    for p in (2, 3):
        while n % p == 0:
            factors.append(p)
            n //= p
    d, step = 5, 2  # 5, 7, 11, 13, 17, 19, ... (steps alternate 2, 4)
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += step
        step = 6 - step
    if n > 1:
        factors.append(n)
    return factors
