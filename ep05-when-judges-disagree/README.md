# Episode 5: When your judges disagree

Measures how much two human raters agree, with and without anchor examples, and measures an LLM judge
the same way. `labels.csv` is a small example set of twenty labels made up for this demo, so swap in your own.

    python3 agreement.py              # agreement and Cohen's kappa, no extra packages
    npm install && npm run length-bias  # asks your judge model to score a short and a padded reply 20 times

The length bias probe talks to the same OpenAI-compatible endpoint as the other episodes (Ollama by default).
