# AI Engineering Lab

> ### [Try the Live Demo](https://keith-ai-data-analyst.streamlit.app/)
> The public demo runs in mock mode on synthetic sample data. No API key or credentials are required.

A FastAPI service and web playground for provider-agnostic LLM text generation, with per-request token usage, estimated cost, and defensive error handling. Built as a hands-on portfolio project for AI application engineering work.

Runs in **mock mode by default**: no API key or network access required.

![Web playground screenshot](docs/images/playground.png)

## Key capabilities

- `POST /generate` behind a provider abstraction (`mock` and `openai`), selected only by server configuration.
- Token usage (input/output/total) and estimated cost per request using configurable per-token prices; unavailable values are `null`, never invented.
- Responsive dark web playground at `/playground` (vanilla HTML/CSS/JS, no build step, no CDNs).
- Sanitized provider errors mapped to stable HTTP statuses.
- Strict input validation (1 to 2,000 character prompts, finite numeric inputs).
- Automated tests with no live API calls, Ruff, GitHub Actions CI, and a non-root Docker image.

## Technology stack

Python 3.13, FastAPI, Pydantic, Uvicorn, OpenAI Python SDK, uv, pytest, Ruff, Docker, GitHub Actions.

## Architecture

```mermaid
flowchart LR
    Browser["Playground (static JS)"] -->|POST /generate| API[FastAPI]
    API --> Svc[AIService<br/>usage + cost]
    Svc --> Factory{Provider factory}
    Factory -->|AI_PROVIDER=mock| Mock[MockProvider]
    Factory -->|AI_PROVIDER=openai| OAI[OpenAIProvider]
    OAI --> OpenAI[(OpenAI API)]
    API -.->|AIProviderError| Err[Sanitized JSON error]
```

## Quick start (local)

Requires Python 3.13 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
AI_PROVIDER=mock uv run uvicorn ai_engineering_lab.main:app --reload
```

Open http://127.0.0.1:8000/playground (API docs at `/docs`).

## Quick start (Docker)

```bash
docker build -t ai-engineering-lab .
docker run --rm -p 8000:8000 ai-engineering-lab
```

The image installs from `uv.lock`, runs as a non-root user, defaults to mock mode, and includes a health check.

## Configuration

Copy `.env.example` to `.env` (git-ignored) for local use. Never commit `.env`.

| Variable | Default | Purpose |
|---|---|---|
| `AI_PROVIDER` | `mock` | `mock` or `openai` |
| `OPENAI_API_KEY` | blank | Required only for `openai` |
| `OPENAI_MODEL` | `gpt-6-luna` | Model identifier |
| `OPENAI_MAX_OUTPUT_TOKENS` | `500` | Output cap |
| `OPENAI_TIMEOUT_SECONDS` / `OPENAI_MAX_RETRIES` | `30` / `2` | SDK timeout and retries |
| `OPENAI_INPUT_PRICE_PER_MILLION` / `OPENAI_OUTPUT_PRICE_PER_MILLION` | blank (`.env.example`: `0.10` / `0.50`) | USD per 1M tokens for cost estimates |

Example values reflect standard short-context `gpt-6-luna` pricing as of 2026-12-08. **Pricing is configurable and subject to change.** The estimate is `tokens x configured price` only; it does not model every billing variation (e.g. cached input, batch or long-context tiers, taxes, or credits), so treat it as an approximation.

Live mode:

```bash
AI_PROVIDER=openai OPENAI_API_KEY=<your-key> uv run uvicorn ai_engineering_lab.main:app
```

## API

| Method | Path | Description |
|---|---|---|
| GET | `/` | Service info |
| GET | `/health` | `{"status": "healthy"}` |
| GET | `/calculate?a=&b=` | Arithmetic demo (finite numbers only; out-of-range result returns 400) |
| POST | `/generate` | Generate text |
| GET | `/playground` | Web UI |
| GET | `/playground/config` | Active provider name only |

```bash
curl -X POST http://127.0.0.1:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Explain database indexes in two sentences."}'
```

Response shape (illustrative values):

```json
{
  "response": "...",
  "provider": "openai",
  "usage": { "input_tokens": 12, "output_tokens": 48, "total_tokens": 60 },
  "estimated_cost_usd": 0.0000252
}
```

`estimated_cost_usd` and any usage field are `null` when the provider or pricing configuration does not supply them.

## Reliability and error handling

- Provider failures are translated to typed application errors with fixed, client-safe messages (e.g. 429 rate limit, 503 quota or unreachable, 504 timeout, 502 other); raw SDK messages, prompts and keys are never returned or logged.
- Timeouts and retries rely on the SDK, with no extra retry layer.
- The playground shows server error text only if it matches a known safe message, distinguishes browser timeouts from connectivity failures, and blocks duplicate submissions.

## Security considerations

- Secrets come from environment variables only; `.env` is git-ignored and excluded from the Docker context.
- Clients cannot choose the provider or model.
- Model output is rendered as text, never HTML.
- **There is no authentication, rate limiting or spending cap.** Any public deployment must use mock mode. Public live mode would first require authentication, rate limiting and provider-side spending controls.

## Testing and CI

```bash
uv run ruff check .
uv run ruff format --check .
AI_PROVIDER=mock OPENAI_API_KEY="" uv run pytest -q
```

GitHub Actions (`.github/workflows/ci.yml`) runs the same checks on every push and pull request from `uv.lock`, in mock mode with read-only permissions and no credentials.

## Status

- **Public Streamlit deployment:** live at https://keith-ai-data-analyst.streamlit.app/ in mock mode, using synthetic sample data. No API credentials are required.
- **GitHub Actions:** the CI workflow's lint and test job (`ruff check`, `ruff format --check`, `pytest`) passed on `main`.
- **Live OpenAI integration: unverified.** The `openai` provider is implemented and covered by automated tests that make no live API calls. It has not been verified against the live OpenAI API.
- **Docker:** the image and CI smoke test are defined in the repo, but local Docker verification has not been confirmed.

## Known limitations

- Single-turn, non-streaming generation; no conversation history.
- No authentication, rate limiting, persistence or metrics.
- Cost is an estimate from configured prices.
- Not hardened or load-tested for production use.

## Future enhancements

Streaming responses, authentication and rate limiting, structured logging and metrics, additional providers, prompt/response evaluation harness.
