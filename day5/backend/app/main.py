from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.app.schemas import OptimizeRequest, OptimizeResponse
from backend.app.services.openai_optimizer import optimize_experience
from backend.app.settings import Settings, get_settings


app = FastAPI(
    title="Internship Experience Optimizer",
    version="1.0.0",
)

settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/optimize", response_model=OptimizeResponse)
def optimize(
    payload: OptimizeRequest,
    app_settings: Settings = Depends(get_settings),
) -> OptimizeResponse:
    return optimize_experience(
        experience=payload.experience,
        target_role=payload.target_role,
        tone=payload.tone,
        settings=app_settings,
    )


frontend_dir = Path(settings.frontend_dir)
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

