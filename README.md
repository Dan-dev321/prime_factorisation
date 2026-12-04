# Prime factorisation
![tests](https://github.com/Dan-dev321/prime-factorisation/actions/workflows/tests.yml/badge.svg)

Several ways of factorising an integer into primes, and a benchmark that times them against each other as n grows.

![Benchmark plot](docs/benchmark.png)

## Methods

| Name | Idea | Worst-case cost |
|---|---|---|
| `original` | Generate every prime up to the largest factor, testing each against all earlier primes | O(n² / log² n) |
| `trial_division` | Divide by 2, then every odd d up to √(what's left) | O(√n) |
| `wheel` | As above but only test 6k ± 1 | O(√n), ~⅓ fewer divisions |
| `sieve` | Sieve of Eratosthenes up to √n, then divide by those primes | O(√n log log n), needs √n memory |
| `pollard_rho` | Miller–Rabin primality test + Pollard's rho (Brent) to split composites | ~O(n^¼) expected |
| `fermat` | Write n = a² − b² = (a − b)(a + b), stepping a up from √n | Fast when n = p·q with p ≈ q; O(n) worst case |

## Reading the plot

The y-axis is logarithmic and the number of digits d is roughly log₁₀ n. So if the time grows like nᵃ, it shows up as a straight line with slope a. The legend gives the fitted slope for each method:

- Trial division, wheel and sieve all come out at about **n^0.5**. They differ only by a constant factor.
- Pollard's rho comes out at about **n^0.25** on semiprimes (n = p·q with p and q the same size), which is its hardest case. On primes it's nearly flat, because Miller–Rabin answers immediately.
- `original` comes out at about **n^1.7** on primes. That's close to the predicted n², with the log² term flattening it a bit at small sizes.
- **Random** numbers are noisy because the cost depends on their second-largest prime factor, and that varies a lot from one number to the next.

## Usage

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m pytest                 # check every method is correct
python benchmark.py              # writes results/benchmark.csv and results/benchmark.png
python benchmark.py --help       # all options
python benchmark.py --methods trial_division pollard_rho --max-digits 40 --budget 3
```

## Adding a method

1. Write it in a new module in `factorisation/`. It should take `n` and return a sorted list of its prime factors.
2. Register it in `METHODS` in `factorisation/__init__.py`.
3. Run `python -m pytest`. The tests check every registered method automatically.

Test sentence for learning Github
