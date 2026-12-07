# AI Engineering Lab

A hands-on engineering project focused on building reliable Python applications using modern development practices and AI-assisted engineering workflows.

## Project Overview

This repository serves as a foundation for developing practical AI engineering skills, including backend development, automated testing, API design, input validation, and AI-assisted software development.

## Technology Stack

- Python 3.13
- FastAPI
- Pydantic
- Uvicorn
- pytest
- Ruff
- uv
- Git and GitHub
- Claude Code
- OpenAI Codex

## Current Features

- REST API with interactive Swagger documentation
- Application health monitoring
- Arithmetic calculation endpoint
- Request parameter validation
- Non-finite numerical input rejection
- Arithmetic overflow protection
- Controlled HTTP error responses
- 27 automated regression tests

## Getting Started

### Install dependencies

```bash
uv sync
```

### Start the application

```bash
uv run uvicorn ai_engineering_lab.main:app --reload --app-dir src
```

### API Documentation

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application welcome response |
| GET | /health | Application health status |
| GET | /calculate | Perform arithmetic operations |

Example request:

```bash
curl "http://127.0.0.1:8000/calculate?a=10&b=2"
```

Example response:

```json
{
  "addition": 12.0,
  "subtraction": 8.0,
  "multiplication": 20.0,
  "division": 5.0
}
```

## Testing and Code Quality

Run automated tests:

```bash
uv run pytest -q
```

Run linting:

```bash
uv run ruff check .
```

Check formatting:

```bash
uv run ruff format --check .
```

Current test baseline: 27 passing tests.

## AI-Assisted Engineering Workflow

This project uses a human-directed, multi-agent development workflow.

- Human engineer: requirements, implementation decisions, manual coding, debugging, and final approval.
- ChatGPT: technical guidance, architecture discussions, and engineering education.
- Claude Code: scoped implementation and automated test development.
- OpenAI Codex: independent code review and defect identification.

AI-generated recommendations are independently evaluated before implementation. Development emphasizes correctness, maintainability, reproducibility, and efficient AI resource utilization.

## Engineering Principles

- Test-driven bug resolution
- Explicit input validation
- Defensive programming
- Independent code review
- Small, controlled changes
- Human ownership of engineering decisions
- Efficient model and token utilization

## Known Technical Debt

- Evaluate the Starlette TestClient dependency deprecation warning.
- Introduce typed API response models.
- Evaluate continuous integration and automated deployment.

## Roadmap

- LLM API integration
- Structured AI responses
- Tool calling
- SQL-powered AI applications
- Retrieval-augmented generation (RAG)
- Agentic workflows
- AI evaluation and observability
- Continuous integration and deployment

## AI Provider Integration

The AI Engineering Lab uses a provider-independent architecture that separates HTTP routing, request validation, business logic, configuration, and AI provider implementations.

### Supported Providers

| Provider | Status |
|---|---|
| Mock | Implemented |
| OpenAI | Planned |
| Anthropic | Planned |

The mock provider generates deterministic responses without requiring external API calls or API credentials.

### Configuration

The application supports the `AI_PROVIDER` environment variable. If no value is provided, the application defaults to `mock`.

Unsupported providers raise an explicit configuration error.

Start the application:

```bash
AI_PROVIDER=mock uv run uvicorn ai_engineering_lab.main:app --app-dir src
```

### Generate Endpoint

`POST /generate`

Example request:

```json
{
  "prompt": "Explain Python."
}
```

Example response:

```json
{
  "response": "Mock response: Explain Python.",
  "provider": "mock"
}
```

Prompts must contain between 1 and 2,000 characters. Invalid requests return HTTP 422.

### Automated Testing

The application currently contains 62 automated tests covering API functionality, provider implementations, request validation, service logic, configuration, and provider creation.

Run the test suite:

```bash
uv run pytest -q
```

Run code quality checks:

```bash
uv run ruff check .
uv run ruff format --check .
```

### Security

API credentials and local environment files must never be committed to source control. The `.env.example` file documents available configuration without exposing secrets.

### Known Issues

The current FastAPI test client produces a Starlette dependency deprecation warning. This does not prevent the automated test suite from passing.
## Author

Keith York

Software engineering and AI application development.