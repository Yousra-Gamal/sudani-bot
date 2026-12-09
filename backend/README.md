# Sudanese-Dialect Customer Support Chatbot: Model and Retrieval Backend

The language model and retrieval code behind an AI chatbot that understands the Sudanese dialect and answers telecom customer inquiries (billing, internet packages, SIM services).

Graduation project, Faculty of Mathematical Sciences and Informatics, University of Khartoum, 2026. Team project. This is an academic project and is not affiliated with any telecom company.

## How it works

For every customer message:

1. **Understand:** the model reads the message with the previous conversation, decides what to do (answer, hand off to an agent, apologize, refuse), and rewrites follow-up messages as complete questions.
2. **Retrieve:** hybrid search over the knowledge base: semantic search (BGE-M3 + FAISS) and keyword search (BM25), merged with Reciprocal Rank Fusion and reranked with a multilingual reranker.
3. **Write:** a fine-tuned Qwen3-8B (4-bit, QLoRA adapter) writes a short, polite reply in the Sudanese dialect, using only the retrieved information.
4. **Validate:** the code checks that every code, price, and quantity in the reply exists in the source, and that the model did not claim an action it cannot do. A failed reply is regenerated.

The system reached **90% query understanding accuracy** on 100 real customer messages.

## Project structure

```
chatbot/
  config.py              settings and paths
  text_utils.py          Arabic normalization, unit/price/code extraction, PII masking
  knowledge_base.py      parses the knowledge-base file
  retrieval_models.py    BGE-M3 embedder and reranker
  retrieval.py           hybrid search (FAISS + BM25 + RRF + rerank)
  prompts.py             prompt templates
  llm.py                 Qwen3-8B + QLoRA adapter
  validation.py          reply checks
  engine.py              the main engine (handle one message)
  chat.py                terminal chat
  run_scenarios.py       conversation scenario tests
  evaluate_retrieval.py  retrieval evaluation and threshold calibration
  report.py              feedback logging and error report
notebooks/
  chatbot_kaggle.ipynb   the same pipeline as one notebook, as it was run on Kaggle (T4 GPU)
tests/
  test_validation.py     unit tests for the reply validator
data/                    see data/README.md (data and adapter are not included)
```

## Setup

```bash
pip install -r requirements.txt
```

The language model needs a CUDA GPU (a Kaggle T4 is enough). Put the knowledge base, the evaluation file, and the adapter where `data/README.md` says, or point to them with environment variables:

```bash
export KB_FILES=data/kb.txt
export EVAL_RETRIEVAL_PATH=data/eval_retrieval.csv
export ADAPTER_PATH=models/qwen3_sudanese_lora
```

## Usage

```bash
python -m chatbot.chat                # chat in the terminal
python -m chatbot.run_scenarios       # run the conversation scenarios
python -m chatbot.evaluate_retrieval  # evaluate retrieval
python -m chatbot.report              # error report from the chat log
python -m pytest tests                # validator unit tests (no GPU needed)
```

Importing the modules loads the retrieval models and the language model (as in the notebook). Set `USE_LLM=0` to skip the language model and work on retrieval only.

## Notes

- Code comments are written in Sudanese Arabic.
- The scenarios in `run_scenarios.py` match the knowledge base used during development, so they will not pass with a different knowledge base.
- The web interface for this chatbot is in a separate part of this repository (see the main README).
