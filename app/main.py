from fastapi import FastAPI

app = FastAPI(title="pkgcheck")

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}