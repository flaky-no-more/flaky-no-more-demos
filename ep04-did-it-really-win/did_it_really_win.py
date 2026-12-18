# did_it_really_win.py: is the new prompt actually better, or did it just get lucky?

import math                      # square roots and the error function for p-values
import random                    # a seeded coin flipper for the "twenty prompts" experiment

ALPHA = 0.05                     # how often we accept being fooled by luck when nothing changed
POWER = 0.80                     # how often we want to catch a real improvement when there is one


def two_proportion_test(passed_a: int, runs_a: int, passed_b: int, runs_b: int) -> tuple[float, float]:
    """Compare two pass rates. Returns (difference B minus A, two-sided p-value)."""
    rate_a = passed_a / runs_a                                       # observed pass rate of version A
    rate_b = passed_b / runs_b                                       # observed pass rate of version B
    pooled = (passed_a + passed_b) / (runs_a + runs_b)               # pass rate if both versions were the same
    se = math.sqrt(pooled * (1 - pooled) * (1 / runs_a + 1 / runs_b))  # how much the gap wobbles by pure chance
    if se == 0:                                                      # both perfect or both zero
        return rate_b - rate_a, 1.0                                  # no evidence of any difference
    z = (rate_b - rate_a) / se                                       # the gap measured in units of chance wobble
    p_value = math.erfc(abs(z) / math.sqrt(2))                       # chance of a gap this big if nothing changed
    return rate_b - rate_a, p_value                                  # the gap and how surprising it is


def z_for(probability: float) -> float:
    """Inverse of the standard normal CDF, found by bisection so we need no extra packages."""
    low, high = -10.0, 10.0                                          # search range wide enough for any sane input
    for _ in range(100):                                             # 100 halvings is far more precision than we need
        mid = (low + high) / 2                                       # try the middle
        if 0.5 * math.erfc(-mid / math.sqrt(2)) < probability:       # CDF at mid is still too small
            low = mid                                                # so the answer is above mid
        else:
            high = mid                                               # otherwise it is below
    return (low + high) / 2                                          # close enough


def runs_per_version(rate_a: float, rate_b: float) -> int:
    """Runs you need on EACH version to reliably detect the gap between rate_a and rate_b."""
    z_alpha = z_for(1 - ALPHA / 2)                                   # false alarm threshold, two-sided
    z_power = z_for(POWER)                                           # how hard we look for a real gap
    variance = rate_a * (1 - rate_a) + rate_b * (1 - rate_b)         # noise from both versions combined
    gap = abs(rate_b - rate_a)                                       # the smallest improvement we care about
    return math.ceil((z_alpha + z_power) ** 2 * variance / gap**2)   # standard sample size formula


def run_prompt(true_rate: float, runs: int, rng: random.Random) -> int:
    """Simulate `runs` test runs of a prompt whose real pass rate is `true_rate`. Returns how many passed."""
    return sum(rng.random() < true_rate for _ in range(runs))         # each run is a weighted coin flip


if __name__ == "__main__":
    print("1) Prompt v1 vs prompt v2, 100 runs each")                # section 1: the classic comparison
    diff, p = two_proportion_test(88, 100, 92, 100)                   # v1 passed 88, v2 passed 92
    print(f"   v1 88/100, v2 92/100 -> gap {diff:+.0%}, p-value {p:.2f}")  # looks like a win, is it?

    print("\n2) Same gap, more runs")                                 # section 2: evidence grows with runs
    for runs in [100, 500, 1000]:                                     # same 88% vs 92%, bigger samples
        diff, p = two_proportion_test(round(0.88 * runs), runs, round(0.92 * runs), runs)
        print(f"   {runs:>4} runs each -> gap {diff:+.0%}, p-value {p:.3f}")

    print("\n3) Runs needed per version to detect a gap (alpha 0.05, power 0.80)")  # section 3: plan before you run
    for a, b in [(0.88, 0.92), (0.88, 0.95), (0.90, 0.901)]:          # a 4 point, a 7 point and a 0.1 point gain
        print(f"   {a:.1%} -> {b:.1%}: {runs_per_version(a, b):,} runs each")

    print("\n4) Twenty prompts that are secretly identical (true pass rate 90%)")  # section 4: the winner's curse
    rng = random.Random(4)                                            # fixed seed so the video and your run match
    scores = [run_prompt(0.90, 50, rng) for _ in range(20)]           # 20 variants, 50 runs each, all the same quality
    best = max(range(20), key=lambda i: scores[i])                    # pick the one that looks best
    print(f"   scores out of 50: {sorted(scores)}")                    # the spread you get from luck alone
    print(f"   best variant: #{best + 1} with {scores[best]}/50 = {scores[best] / 50:.0%}")
    rerun = run_prompt(0.90, 500, rng)                                # the honest check: fresh, held out runs
    print(f"   same variant on 500 fresh held out runs: {rerun}/500 = {rerun / 500:.0%}")
