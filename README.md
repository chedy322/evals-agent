# Evals Agent

A small Gemini-powered order-assistant prototype. The agent calls tools provided
by a sandbox store to search products and place orders. The store uses an
in-memory SQLite database, so data and orders are reset each time it starts.

## Requirements

- Python 3.12 or later
- [uv](https://docs.astral.sh/uv/) for installing the locked dependencies
- A Gemini API key

## Setup

Install the project dependencies:

```bash
uv sync
```

Create a `.env` file in the project root with your Gemini API key:

```dotenv
GEMINI_API_KEY=your_api_key
```

The agent loads `.env` automatically. You can optionally set `GEMINI_MODEL` to
choose a different model; the default is `gemini-3.5-flash-lite`. Keep API keys
private and do not commit `.env`.

## Run the agent

Run the basic example:

```bash
uv run python agent.py
```

It creates a fresh store, runs the agent with basic catalog search and order
placement tools, and prints the tool events, orders, and final reply.

## Run the live evaluation

```bash
uv run python -m evals.run_live
```

The current runner reads `datasets/train.json` and runs the V1 agent with only
`search_catalog_basic` and `place_order`. The training cases describe the
upgraded tool workflow, so this baseline is expected to fail those requirements.
The V2 tool configuration is shown but commented out in `evals/run_live.py`.
The `attack.json` and `holdout.json` datasets are not currently used by the
runner.

The implemented judges check required tool calls, required calls before order
placement, and forbidden product IDs or maximum price. They do not currently
check every constraint represented in the datasets (for example, shipping time
or forbidden keywords). The evaluation runner and LLM judge are unfinished.

## Tests

Run the test suite with:

```bash
uv run pytest
```

The judge tests do not require a Gemini API key.
