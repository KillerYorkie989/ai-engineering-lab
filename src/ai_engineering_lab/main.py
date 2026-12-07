
from fastapi import FastAPI

app = FastAPI(
    title="AI Engineering Lab",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Engineering",
        "developer": "Keith York",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/calculate")
def calculate(a: float, b: float):
    return {
        "addition": a + b,
        "subtraction": a - b,
        "multiplication": a * b,
        "division": a / b if b != 0 else None
    }
