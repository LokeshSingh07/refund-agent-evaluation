# Agent Evaluation

A LangChain-based customer support & refund agent project with input/output guardrails, a local mock order database, and evaluation support.

## Project Structure

```text
src/
├── agent/          # Agent setup, LLM config, prompts, tools, and guardrails
├── db/             # Local mock user and purchase history store
├── evaluation/     # Agent evaluation modules
├── utils/          # Logging and response/print formatting helpers
└── main.py         # Application entry point
```

## Setup

1. Create and activate a virtual environment (Python 3.12+):
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure your environment variables in `.env` (e.g. `OPENAI_API_KEY`).

## Run

Run the interactive agent:
```bash
PYTHONPATH=src python -m agent.agent
```

## Author & Developer

**Lokesh Singh**
Full-Stack Developer who handles the boring stuff so users don't have to. 😄

- **Portfolio**: [codewithlokesh.com](https://codewithlokesh.com)
- **GitHub**: [@LokeshSingh07](https://github.com/LokeshSingh07)
