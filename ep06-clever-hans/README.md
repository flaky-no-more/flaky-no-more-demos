# Episode 6: Clever Hans. Your AI passed. Did it read the question?

Five sofa requests, each with one right answer. The catalog stays the same, and the only thing that
changes is where the right sofa sits in the list: first or last. If the pass rate moves, the assistant
was leaning on position, not on what the customer asked for.

    python3 clever_hans.py

Runs against your model (Ollama with llama3.2 by default, or BOT_BASE_URL, BOT_MODEL and BOT_API_KEY).
To try it without a model, use the built-in mock bot:

    python3 clever_hans.py --mock

Change the number of runs per request with `--runs 50`. No extra packages needed, only Python 3.
The significance test is the same two-proportion test from episode 4.
