from fastapi import FastAPI

app = FastAPI(title="Bayesian Platform")


@app.get("/api/health")
def health():
    return {"status": "ok"}
