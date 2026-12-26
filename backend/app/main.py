from fastapi import FastAPI

app = FastAPI(title="Bayesian Platform")


@app.get("/api/health")
def health():
    return {"status": "ok"}

from app.api.v1 import api_router
app.include_router(api_router)
