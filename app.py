from fastapi import FastAPI
from pydantic import BaseModel

from cli import predict_url


app = FastAPI(
    title="Suspicious URL Detector",
    description="Classifies URLs as safe or suspicious and explains flagged URLs in plain English.",
    version="1.0.0",
)


class UrlRequest(BaseModel):
    url: str


@app.get("/")
def root():
    return {
        "message": "Suspicious URL Detector API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }


@app.post("/predict")
def predict(request: UrlRequest):
    return predict_url(request.url)