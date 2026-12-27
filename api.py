import os
from fastapi import FastAPI, Header, HTTPException, Query

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/generate")
def generate(
    prompt: str = Query(..., min_length=1),
    x_api_key: str | None = Header(default=None),
):
    expected_key = os.getenv("API_KEY")
    if not expected_key or x_api_key != expected_key:
        raise HTTPException(status_code=401, detail="Invalid API key")

    return {"prompt": prompt, "status": "api_working"}