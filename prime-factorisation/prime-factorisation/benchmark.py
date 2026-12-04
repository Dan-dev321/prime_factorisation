"""Time every factorisation method against the number of digits of n.

Three kinds of input, because the running time depends on n's factors,
not just its size:
  primes      worst case for trial division (it must go all the way to sqrt n)
  semiprimes  n = p * q with p, q about the same size; worst case for Pollard's rho
  random      a typical n of that many digits

All methods get exactly the same numbers. A method is dropped for larger
sizes once a single call takes longer than --budget seconds, since it only
gets slower from there.

Examples:
  python benchmark.py
  python benchmark.py --max-digits 30 --samples 7 --budget 2
  python benchmark.py --methods trial_division wheel sieve --families primes
"""

import argparse
import csv
import math
import random
import statistics
import time
from pathlib import Path

import matplotlib.pyplot as plt

from factorisation import METHODS
from factorisation.pollard_rho import is_prime

FAMILIES = ("primes", "semiprimes", "random")

# Fixed colour (and marker) per method, so a method looks the same in every
# panel and every run, whichever methods are selected.
STYLE = {
    "original": ("#257de0", "o"),
    "trial_division": ("#f47230", "s"),
    "wheel": ("#00b894", "^"),
    "sieve": ("#f2a600", "D"),
    "pollard_rho": ("#ee7fac", "v"),
}
FALLBACK_STYLE = ("#6a4ce2", "P")
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"


# ---------- inputs ----------

def random_prime(digits, rng):
    lo, hi = 10 ** (digits - 1), 10**digits - 1
    while True:
        n = rng.randint(lo, hi)
        if is_prime(n):
            return n


def make_input(family, digits, rng):
    if family == "primes":
        return random_prime(digits, rng)
    if family == "random":
        return rng.randint(10 ** (digits - 1), 10**digits - 1)
    if family == "semiprimes":
        while True:  # retry until the product has exactly `digits` digits
            p = random_prime((digits + 1) // 2, rng)
            q = random_prime(max(1, digits // 2), rng)
            if len(str(p * q)) == digits:
                return p * q
    raise ValueError(family)


# ---------- timing ----------

def time_call(fn, n):
    """Seconds for one call of fn(n). Very fast calls are repeated and
    averaged, because a single sub-millisecond timing is mostly noise."""
    start = time.perf_counter()
    result = fn(n)
    elapsed = time.perf_counter() - start
    if math.prod(result) != n:
        raise AssertionError(f"wrong answer for {n}: {result}")
    if elapsed < 1e-3:
        reps = min(1000, int(1e-3 / max(elapsed, 1e-7)) + 1)
        start = time.perf_counter()
        for _ in range(reps):
            fn(n)
        elapsed = (time.perf_counter() - start) / reps
    return elapsed


def run(methods, families, max_digits, samples, budget, seed):
    rng = random.Random(seed)
    # Same inputs for every method: inputs[(family, digits)] = [n1, n2, ...]
    inputs = {}
    for family in families:
        start_digits = 2 if family == "semiprimes" else 1
        for d in range(start_digits, max_digits + 1):
            inputs[family, d] = [make_input(family, d, rng) for _ in range(samples)]

    rows = []  # dicts: method, family, digits, median, min, max
    for family in families:
        print(f"\n== {family} ==")
        for name in methods:
            fn = METHODS[name]
            for d in sorted(k[1] for k in inputs if k[0] == family):
                times, too_slow = [], False
                try:
                    for n in inputs[family, d]:
                        times.append(time_call(fn, n))
                        if times[-1] > budget:
                            too_slow = True
                            break
                except MemoryError as e:
                    print(f"  {name:15s} stopped at {d} digits: {e}")
                    break
                rows.append(dict(method=name, family=family, digits=d,
                                 median=statistics.median(times), min=min(times), max=max(times)))
                print(f"  {name:15s} {d:3d} digits  median {rows[-1]['median']:.2e} s")
                if too_slow:
                    print(f"  {name:15s} over {budget}s budget, skipping larger sizes")
                    break
    return rows


# ---------- output ----------

def fitted_exponent(points):
    """Slope a of log10(time) against digits, on the points above timing noise.

    digits is roughly log10(n), so time ~ 10^(a * digits) means time ~ n^a.
    Trial division on primes should give about 0.5; Pollard's rho on
    semiprimes about 0.25.
    """
    pts = [(d, math.log10(t)) for d, t in points if t > 1e-4]
    if len(pts) < 3:
        return None
    xs, ys = zip(*pts)
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in pts) / sxx if sxx else None


def plot(rows, methods, families, path, show):
    fig, axes = plt.subplots(1, len(families), figsize=(5.2 * len(families), 4.6),
                             sharey=True, squeeze=False)
    for ax, family in zip(axes[0], families):
        for name in methods:
            pts = [r for r in rows if r["method"] == name and r["family"] == family]
            if not pts:
                continue
            colour, marker = STYLE.get(name, FALLBACK_STYLE)
            xs = [r["digits"] for r in pts]
            a = fitted_exponent([(r["digits"], r["median"]) for r in pts])
            label = name + (f"  (~n^{a:.2f})" if a is not None else "")
            ax.fill_between(xs, [r["min"] for r in pts], [r["max"] for r in pts],
                            color=colour, alpha=0.15, linewidth=0)
            ax.plot(xs, [r["median"] for r in pts], color=colour, marker=marker,
                    markersize=5, linewidth=2, label=label)
        ax.set_yscale("log")
        ax.set_title(family, color=INK, fontsize=12, loc="left")
        ax.set_xlabel("digits in n", color=MUTED)
        ax.grid(True, which="major", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#c2c2c2")
        ax.tick_params(colors=MUTED)
        ax.legend(fontsize=8, frameon=False, labelcolor=INK)
    axes[0][0].set_ylabel("seconds per call (median, log scale)", color=MUTED)
    fig.suptitle("Prime factorisation: time vs size of n   (band = min to max over samples)",
                 color=INK, fontsize=13, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    print(f"\nSaved plot to {path}")
    if show:
        plt.show()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--methods", nargs="+", choices=list(METHODS), default=list(METHODS))
    parser.add_argument("--families", nargs="+", choices=FAMILIES, default=list(FAMILIES))
    parser.add_argument("--max-digits", type=int, default=24)
    parser.add_argument("--samples", type=int, default=5, help="numbers per size (median is plotted)")
    parser.add_argument("--budget", type=float, default=1.0, help="seconds; drop a method once one call exceeds this")
    parser.add_argument("--seed", type=int, default=1, help="same seed = same numbers, so runs are comparable")
    parser.add_argument("--out", default="results", help="folder for the CSV and plot")
    parser.add_argument("--show", action="store_true", help="also open the plot in a window")
    args = parser.parse_args()

    rows = run(args.methods, args.families, args.max_digits, args.samples, args.budget, args.seed)

    out = Path(args.out)
    out.mkdir(exist_ok=True)
    with open(out / "benchmark.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "family", "digits", "median", "min", "max"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved data to {out / 'benchmark.csv'}")
    plot(rows, args.methods, args.families, out / "benchmark.png", args.show)


if __name__ == "__main__":
    main()
