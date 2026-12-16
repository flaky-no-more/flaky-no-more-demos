# Episode 2: Release evidence for an AI feature

Four ways of asking for the same sofa, 25 runs each. The reporter writes `evidence-report.md` with
results by phrasing, failures by rule, the real failing replies, the prompt version and a release decision.

## Run it

    ollama pull llama3.2
    npm install
    npm run evidence

Then open `evidence-report.md`. It also writes `evidence.json`, which episode 3 reads.
