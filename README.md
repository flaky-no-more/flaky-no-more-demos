# Flaky No More: demo code

Code for the first three videos. Every line is commented.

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
