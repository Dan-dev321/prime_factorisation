"""Prime factorisation methods.

Every method takes an integer n >= 1 and returns its prime factors in
ascending order, with repeats, e.g. 360 -> [2, 2, 2, 3, 3, 5].

To add a method: write it in its own module, then register it in METHODS.
The tests and the benchmark pick it up automatically.
"""

from . import fermat, original, pollard_rho, sieve, trial_division

METHODS = {
    "original": original.factorise,
    "trial_division": trial_division.trial_division,
    "wheel": trial_division.wheel,
    "sieve": sieve.factorise,
    "pollard_rho": pollard_rho.factorise,
    "fermat": fermat.factorise,
}
