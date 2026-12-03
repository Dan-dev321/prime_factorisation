import time
import random
import matplotlib.pyplot as plt

def prime_factors(n):
    factors = []
    while n % 2 == 0:
        factors.append(2)
        n //= 2
    d = 3
    while d * d <= n:          # only need to go up to sqrt(remaining n)
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 2                 # odd numbers only
    if n > 1:                  # whatever's left has no factor <= sqrt, so it's prime
        factors.append(n)
    return factors



rng = 300


y_array = []
x_array = []

num = random.randint(1, 9)
num_str = str(random.randint(1, 9))
while len(str(num)) < rng:
    start = time.perf_counter()
    f = prime_factors(num)
    end = time.perf_counter()
    print(f"the prime factors of {num} are: {f}")
    print(f"It took {end - start:.8f} seconds")
    x_array.append(len(str(num)))
    y_array.append(round(end - start, 4))
    num_str = str(random.randint(1, 9))
    num = int(str(num) + num_str)

    plt.plot(x_array, y_array, 'o')
    plt.show()

