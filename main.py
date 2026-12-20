import os
from math import gcd

# Small primes by sieve, for stripping easy factors first.
_s = bytearray(b"\x01") * 1000
PRIMES = []
for _i in range(2, 1000):
    if _s[_i]:
        PRIMES.append(_i)
        _s[_i * _i :: _i] = b"\x00" * len(_s[_i * _i :: _i])


PRIMORIAL = 1
for _p in PRIMES:
    PRIMORIAL *= _p


def is_prime(n):
    # Callers only pass odd n > 1 with no prime factor below 1000,
    # or a prime below 1000 left over by the p*p break; MR decides both.
    if n < 2:
        return False
    d = n - 1
    r = (d & -d).bit_length() - 1
    d >>= r
    # Deterministic Miller-Rabin bases for n < 2^64.
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n):
    """Brent's Pollard rho; returns a nontrivial factor of composite n."""
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y = 2
        m = 128
        g = 1
        r = 1
        q = 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1  # this constant closed without a factor; try the next


def sigma(x):
    factors = {}
    n = x
    # One C-level gcd against the primorial skips trial division entirely
    # for numbers with no small factor (primes, hard semiprimes).
    if gcd(n, PRIMORIAL) != 1:
        for p in PRIMES:
            if p * p > n:
                break
            while n % p == 0:
                factors[p] = factors.get(p, 0) + 1
                n //= p
            if n == 1:
                break
    stack = [n] if n > 1 else []
    while stack:
        n = stack.pop()
        if n == 1:
            continue
        if is_prime(n):
            factors[n] = factors.get(n, 0) + 1
        else:
            d = rho(n)
            stack.append(d)
            stack.append(n // d)
    out = 1
    for p, e in factors.items():
        out *= (p ** (e + 1) - 1) // (p - 1)
    return out


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    cache = {}
    out = []
    for x in nums[1 : 1 + nums[0]]:
        if x not in cache:
            cache[x] = sigma(x)
        out.append(str(cache[x]))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write(solve(data))
    else:
        import sys

        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
