import math

from fastapi import FastAPI, HTTPException
from pydantic import FiniteFloat

from ai_engineering_lab.ai.factory import create_provider
from ai_engineering_lab.ai.models import GenerateRequest, GenerateResponse
from ai_engineering_lab.ai.service import AIService
from ai_engineering_lab.config import load_settings

app = FastAPI(title="AI Engineering Lab", version="0.1.0")
settings = load_settings()

provider = create_provider(settings.ai_provider)

ai_service = AIService(
    provider=provider,
    provider_name=settings.ai_provider,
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
