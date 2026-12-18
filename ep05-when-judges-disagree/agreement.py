# agreement.py: do your raters (and your LLM judge) actually agree, or does it only look that way?

import csv                       # the example labels live in a small CSV file
import sys                       # to accept an optional path to another labels file
from pathlib import Path         # simple file handling


def percent_agreement(a: list[str], b: list[str]) -> float:
    """Share of items where both raters gave the same label."""
    return sum(x == y for x, y in zip(a, b)) / len(a)               # matches divided by items


def cohens_kappa(a: list[str], b: list[str]) -> float:
    """Agreement corrected for the agreement you would get by chance alone. 1 is perfect, 0 is coin flipping."""
    observed = percent_agreement(a, b)                               # how often they really agreed
    labels = set(a) | set(b)                                         # every label either rater used
    expected = sum((a.count(l) / len(a)) * (b.count(l) / len(b)) for l in labels)  # chance both pick the same label
    if expected == 1:                                                # both raters always used one label
        return 1.0                                                   # nothing to correct for
    return (observed - expected) / (1 - expected)                    # how much better than chance they did


def report(name: str, a: list[str], b: list[str]) -> None:
    """Print one comparison: raw agreement, kappa, and how often each side said fail."""
    print(f"{name:<32} agree {percent_agreement(a, b):4.0%}   kappa {cohens_kappa(a, b):5.2f}   "
          f"fails {a.count('fail'):>2} vs {b.count('fail'):>2}")    # fail counts expose a lenient or strict rater


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("labels.csv")  # default: example set
    rows = list(csv.DictReader(path.open()))                         # one row per assistant reply
    col = lambda key: [r[key] for r in rows]                         # pull one rater's labels as a list

    report("Rater A vs B, no anchors", col("rater_a_before"), col("rater_b_before"))  # same rubric, no examples
    report("Rater A vs B, with anchors", col("rater_a_after"), col("rater_b_after"))  # after agreeing on examples

    disagreements = [r["reply_id"] for r in rows if r["rater_a_after"] != r["rater_b_after"]]  # still split
    print(f"Still split after anchors: replies {', '.join(disagreements)}  <- read these, do not average them")

    report("LLM judge vs rater A", col("judge"), col("rater_a_after"))  # the judge measured like any other rater
