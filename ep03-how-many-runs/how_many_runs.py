# how_many_runs.py: how sure can you be about an AI feature's pass rate, and how many runs do you need?

import json                      # to read the counts saved by the episode 2 reporter
import math                      # square roots for the interval formula
import sys                       # to accept an optional path to evidence.json
from pathlib import Path         # simple file handling

Z = 1.96                         # z value for a 95% confidence level


def wilson_interval(passed: int, runs: int, z: float = Z) -> tuple[float, float]:
    """Return the Wilson score interval for a pass rate (lower, upper), both between 0 and 1."""
    if runs == 0:                                                    # no data means we know nothing
        return 0.0, 1.0                                              # the honest interval is everything
    p = passed / runs                                                # observed pass rate
    denominator = 1 + z**2 / runs                                    # shrinks the interval as runs grow
    centre = p + z**2 / (2 * runs)                                   # pulls the centre toward 50% for small samples
    margin = z * math.sqrt(p * (1 - p) / runs + z**2 / (4 * runs**2))  # how far either side we can be off
    return (centre - margin) / denominator, (centre + margin) / denominator  # final lower and upper bounds


def rule_of_three(runs: int) -> float:
    """With zero failures in `runs` runs, the true failure rate is below roughly 3/runs (95% confidence)."""
    return 3 / runs                                                  # quick mental math version of the zero failure bound


def runs_needed(expected_rate: float, target_lower: float, max_runs: int = 5000) -> int | None:
    """Smallest number of runs whose lower bound clears `target_lower`, if the feature really passes at `expected_rate`."""
    for runs in range(1, max_runs + 1):                              # try sample sizes one by one
        passed = round(expected_rate * runs)                         # the pass count we would expect to see
        lower, _ = wilson_interval(passed, runs)                     # how low the true rate could still be
        if lower >= target_lower:                                    # first size that is convincing enough
            return runs                                              # done
    return None                                                      # not reachable within max_runs


def show(passed: int, runs: int) -> None:
    """Print one line: observed rate and the range the true rate probably sits in."""
    lower, upper = wilson_interval(passed, runs)                     # compute the interval
    print(f"{passed:>4}/{runs:<4} observed {passed / runs:6.1%}   true rate likely {lower:6.1%} to {upper:6.1%}")  # aligned output


if __name__ == "__main__":
    print("Same pass rate, very different confidence:")              # section 1: why sample size matters
    for passed, runs in [(1, 1), (9, 10), (45, 50), (450, 500)]:     # always 90% or 100% observed
        show(passed, runs)                                           # print each case

    print("\nAll green does not mean perfect:")                      # section 2: the rule of three
    for runs in [10, 50, 100, 300]:                                  # growing samples with zero failures
        print(f"{runs:>4} runs, 0 failures -> failure rate could still be up to about {rule_of_three(runs):.0%}")

    print("\nRuns needed to prove the true pass rate is at least 90%:")  # section 3: planning a test budget
    for expected in [0.99, 0.97, 0.95]:                              # how good we believe the feature is
        print(f"  if it really passes {expected:.0%} of the time: {runs_needed(expected, 0.90)} runs")

    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("../ep02-release-evidence/evidence.json")  # optional input
    if path.exists():                                                # only if episode 2 has been run
        data = json.loads(path.read_text())                          # read the counts saved by the reporter
        print("\nYour latest evidence run, overall:")                # section 4: apply it to real data
        show(data["passed"], data["total"])                          # interval for the whole run

        print("\nSame run, by phrasing:")                            # section 5: slices hide behind averages
        for name, s in data.get("slices", {}).items():               # one line per slice, if the reporter saved them
            print(f"  {name:<12}", end="")                           # slice name, padded so columns line up
            show(s["passed"], s["total"])                            # its own, wider interval

        stated = data.get("avgStated")                               # the confidence the model claimed, on average
        if stated is not None:                                       # only if the model gave one
            lower, upper = wilson_interval(data["passed"], data["total"])  # what the evidence supports
            print(f"\nThe model said it was {stated:.0f}% sure on average.")  # section 6: claimed vs measured
            print(f"The evidence says the true pass rate is {lower:.0%} to {upper:.0%}.")  # the number you can defend
