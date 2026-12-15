"""Write one-based, paired bootstrap indices for base R, using SplitMix64."""

MASK = (1 << 64) - 1


def uniform(seed):
    while True:
        seed = (seed + 0x9E3779B97F4A7C15) & MASK
        x = ((seed ^ (seed >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        x = ((x ^ (x >> 27)) * 0x94D049BB133111EB) & MASK
        yield ((x ^ (x >> 31)) >> 11) / (1 << 53)


if __name__ == "__main__":
    for seed in (20261215, 19):
        g = uniform(seed)
        for _ in range(4096):
            print(seed, *(1+int(next(g)*12) for _ in range(12)))
