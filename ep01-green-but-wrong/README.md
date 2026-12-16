# Episode 1: Your AI test is green. The answer is still wrong.

Video: https://youtu.be/DWaTXchQWNA

A test that only checks "a sofa showed up" stays green while the assistant blows the customer's budget.
This folder shows that test, why a golden-answer check fails on correct replies, and the fix:
strict checks on what must always hold, loose ones on what's allowed to vary.

## Run it

    ollama pull llama3.2
    npm install
    npm run test:20

`test:20` runs every test 20 times and prints a pass rate, because one green run proves very little.
To use a hosted model, set `BOT_BASE_URL`, `BOT_MODEL` and `BOT_API_KEY`.
