# Sudani Bot: Sudanese-Dialect Customer Support Chatbot

An AI chatbot that understands the Sudanese dialect and answers telecom customer inquiries (billing, internet packages, SIM services). This repository contains the web interface and the model and retrieval code.

Graduation project, Faculty of Mathematical Sciences and Informatics, University of Khartoum, 2026. Team project. This is an academic project and is not affiliated with Sudani or any telecom company.

## Screenshots

![Chat home screen](screenshots/home.png)
![Answering a question about packages](screenshots/packages.png)
![Follow-up question](screenshots/follow-up.png)

## Live demo availability

The interface is deployed at https://sudani-bot.vercel.app. The language model and retrieval backend run on free-tier GPU resources that I start on demand, so the live chat responds only while the backend is running. If you would like to see it live, please contact me and I will start a session. The screenshots above show the full flow.

## How it works

1. The customer sends a message in the Sudanese dialect through the web interface.
2. The system rewrites follow-up messages and splits multi-question messages.
3. It retrieves relevant records from a knowledge base of 186 service records, combining semantic search (BGE-M3, FAISS) and keyword search (BM25), merged with Reciprocal Rank Fusion and reranked.
4. A fine-tuned Qwen3-8B model (QLoRA) writes a short, polite reply in the Sudanese dialect.
5. A validation step checks the reply against the retrieved information before it reaches the customer.

The system reached 90% query understanding accuracy on 100 real customer messages.

## My contribution

Fine-tuning of the language model, the RAG pipeline, and the design and development of this web interface.

## Tech stack

- **Interface:** Next.js, TypeScript, CSS
- **Model and retrieval:** Python, Hugging Face, QLoRA, Qwen3-8B, BGE-M3, FAISS, BM25

## Repository structure

- `app/`, `public/`: the web interface (Next.js)
- [`backend/`](backend/): the model and retrieval code, with its own README

## Run the interface locally

```bash
npm install
# set the backend URL in .env.local
npm run dev
```

Then open http://localhost:3000.
