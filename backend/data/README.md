# Data

The knowledge base, the evaluation file, and the model adapter are **not included** in this repository.

## Knowledge base (`data/kb.txt`)

A plain text file. Each record starts with `## Title`. A line `@company: name` sets the company for the records that follow it.

```
@company: example
## Service name
الفئة: category
مرتبط: related words that help the search
تنبيه: a note for the assistant (optional)
صالح حتى: 2026-12-31 (optional)
The body of the record: prices, codes, and steps.
```

Records whose `صالح حتى` date has passed are ignored when the knowledge base is loaded.

## Retrieval evaluation (`data/eval_retrieval.csv`)

A CSV with two columns: `question` and `expected` (the expected record title; use `|` between alternatives; leave empty for questions that are out of scope).

## Adapter

The QLoRA adapter is expected at `models/qwen3_sudanese_lora` (see `ADAPTER_PATH` in `chatbot/config.py`).
