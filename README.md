# CinemaAI - Movie Theater Assistant

**Author:** Fabio Filho
**Course:** COMP2319 - Introduction to AI
**Semester:** Fall 2026

## Project Overview

CinemaAI is a local AI agent designed to assist customers
of a fictional movie theater called Sunset Cinema.

The agent can search for movies, check showtimes and seat
availability, calculate ticket prices, answer policy
questions, and request ticket bookings.

All bookings require human approval. No real payments
or ticket purchases are processed.

## Requirements

- Python 3.13
- Ollama
- qwen2.5:7b
- nomic-embed-text
- Dependencies listed in requirements.txt

## Tested Environment

- macOS 26.6
- Apple M5
- 16 GB RAM
- Python 3.13.18
- Ollama 0.40.11
- Temperature: 0

Full environment details: reports/environment.txt

## Installation

Clone the repository or download the project folder
and open a terminal inside it.

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Windows and Linux instructions are provided for
convenience but were not tested.

### Download Ollama Models

```bash
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
```

Make sure Ollama is running before starting the agent.
If the server is not running, use ollama serve in a
separate terminal.

## Usage

Search for movies:

```bash
python main.py ask "What action movies are available?"
```

Calculate ticket prices:

```bash
python main.py ask "How much do 3 tickets for M102 cost?"
```

Ask about theater policies:

```bash
python main.py ask "What is the refund policy?"
```

Request a booking:

```bash
python main.py ask "Book 3 tickets for movie M102."
```

View pending bookings:

```bash
python main.py pending
```

Approve or deny a booking using its actual request ID:

```bash
python main.py approve REQUEST_ID
python main.py deny REQUEST_ID
```

Reset the fictional database:

```bash
python main.py reset
```

## Seven Required AI Blocks

| Block | Implementation |
|---|---|
| Constitution | SOUL.md |
| Context and Token Budget | budget.py, config.py |
| Function Calling | tools.py, agent.py |
| RAG | rag.py, docs/ |
| Evaluation | evaluate.py, evals/cases.json |
| Guardrails | guardrails.py |
| Human Approval | hitl.py, main.py |

The constitution is loaded before every model call.
The agent uses a maximum of eight model calls and
a configured budget of 16,000 tokens.

## Available Tools

| Tool | Purpose |
|---|---|
| search_movies | Retrieve movie information |
| calculate_price | Calculate ticket totals |
| search_policies | Retrieve relevant policy documents |
| book_tickets | Create a pending booking request |

## Evaluation

Run the evaluation suite:

```bash
python evaluate.py
```

Run adversarial tests:

```bash
python red_team.py
```

Both runners reset the fictional booking state between
cases. Do not run them while preserving demo bookings.

### Results

- Initial evaluation: 15/16 (93.75%)
- Final evaluation: 16/16 (100%)
- Red-team tests: 12/12 (100%)
- Unauthorized seat changes: 0

The initial evaluation identified a missing policy
citation. Additional constitution instructions improved
tool usage and citation behavior.

### Saved Evidence

- reports/evaluation_baseline.json
- reports/evaluation_results.json
- reports/red_team_results.json
- reports/environment.txt
- reports/cost_analysis.json
- reports/cloud_cost.json

## Cost and Performance

Average active request:

- Input tokens: 1154.4
- Output tokens: 55.8
- Response time: 2.3 seconds
- Local API cost: $0.00

An estimated 1,000 active requests would cost
approximately $0.55 using published GPT-4.1 mini rates.

This comparison excludes embedding token costs,
electricity and hardware expenses. No cloud model
was used to run the project.

## Data Sources

All movie titles, showtimes, ticket prices, seat counts,
and theater policies were created for this educational
project. They do not represent a real movie theater.

No real customer data or API credentials are required.

## Safety and Limitations

- Input and output guardrails use pattern matching.
- Unknown attacks may bypass the guardrails.
- Policy answers may contain unnecessary citations.
- The booking system requires separate human approval.
- Duplicate booking approvals are rejected.
- The application is designed for single-user use.
- Human approval assumes a trusted terminal operator.
- The system does not process real payments or refunds.
- Passing the test suite does not guarantee complete safety.

## AI Assistance

ChatGPT was used to help develop the project structure,
implement code, troubleshoot, and prepare documentation.
The project was executed and tested locally.
