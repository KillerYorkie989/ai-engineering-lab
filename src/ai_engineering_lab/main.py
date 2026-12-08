import logging
import math
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import FiniteFloat

from ai_engineering_lab.ai.errors import AIProviderError
from ai_engineering_lab.ai.factory import create_provider
from ai_engineering_lab.ai.models import GenerateRequest, GenerateResponse
from ai_engineering_lab.ai.service import AIService
from ai_engineering_lab.config import load_settings

logger = logging.getLogger(__name__)

PLAYGROUND_DIR = Path(__file__).parent / "static" / "playground"

app = FastAPI(title="AI Engineering Lab", version="0.1.0")
settings = load_settings()

provider = create_provider(
    settings.ai_provider,
    api_key=settings.openai_api_key,
    model=settings.openai_model,
    max_output_tokens=settings.openai_max_output_tokens,
    timeout_seconds=settings.openai_timeout_seconds,
    max_retries=settings.openai_max_retries,
)

ai_service = AIService(
    provider=provider,
    provider_name=settings.ai_provider,
    input_price_per_million=settings.openai_input_price_per_million,
    output_price_per_million=settings.openai_output_price_per_million,
)


@app.exception_handler(AIProviderError)
def handle_ai_provider_error(request: Request, exc: AIProviderError) -> JSONResponse:
    # Log only sanitized metadata: never raw SDK messages, bodies, keys or prompts.
    cause = exc.__cause__
    logger.error(
        "AI provider error",
        extra={
            "error_type": type(exc).__name__,
            "status_code": exc.status_code,
            "cause_type": type(cause).__name__ if cause else None,
        },
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.public_message},
    )


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Engineering",
        "developer": "Keith York",
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/calculate")
def calculate(a: FiniteFloat, b: FiniteFloat):
    results = {
        "addition": a + b,
        "subtraction": a - b,
        "multiplication": a * b,
        "division": a / b if b != 0 else None,
    }

    for operation, value in results.items():
        if value is not None and not math.isfinite(value):
            raise HTTPException(
                status_code=400,
                detail=f"{operation} result is out of range",
            )

    return results


@app.post("/generate")
def generate(request: GenerateRequest) -> GenerateResponse:
    response = ai_service.generate(request)
    return response


@app.get("/playground/config")
def playground_config() -> dict[str, str]:
    # Expose only the provider name: never keys, models or environment values.
    return {"provider": settings.ai_provider}


@app.get("/playground", include_in_schema=False)
def playground() -> FileResponse:
    return FileResponse(PLAYGROUND_DIR / "index.html")


app.mount(
    "/playground/static", StaticFiles(directory=PLAYGROUND_DIR), name="playground"
)
