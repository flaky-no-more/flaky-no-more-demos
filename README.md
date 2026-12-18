# Flaky No More: demo code

Code for the videos. Every line is commented.

The demos talk to a small shopping assistant for a made-up furniture store, HomeNest. It runs on any
OpenAI-compatible endpoint. By default that is Ollama on your machine (free):

    ollama pull llama3.2

To use a hosted model instead, set BOT_BASE_URL, BOT_MODEL and BOT_API_KEY.

## ep01-green-but-wrong
A test that only checks "a sofa showed up" stays green while the pick breaks the budget.
A golden answer test fails on correct answers. The fix: strict checks on what must always hold.

    npm install
    npm run test:20

## ep02-release-evidence
Four ways to ask for the same sofa, 25 runs each. The reporter writes evidence-report.md with
results by phrasing, failures by rule, real failing replies, the prompt version and a release decision.

    npm install
    npm run evidence

## ep03-how-many-runs
Turns pass counts into honest ranges, and tells you how many runs you need. Reads ep02's evidence.json.

    python3 how_many_runs.py

## ep04-did-it-really-win
Is the new prompt really better? A two-proportion test, how many runs you need to detect a gap,
and twenty identical prompts that show how picking the best one fools you (seeded simulation, no model).

    python3 did_it_really_win.py

## ep05-when-judges-disagree
How much do two raters agree, with and without anchor examples, and how does an LLM judge compare?
`labels.csv` is a made-up example set. The length bias probe asks your judge model to score a short and a padded reply.

    python3 agreement.py
    npm install && npm run length-bias

## ep06-clever-hans
Does the assistant read the request, or just the order of the catalog? Same requests, the right sofa
listed first or last, and the episode 4 test on the gap. `--mock` runs it without a model.

    python3 clever_hans.py
