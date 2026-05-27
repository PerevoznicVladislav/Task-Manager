import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
LOCAL_SITE_PACKAGES = BASE_DIR / "venv" / "Lib" / "site-packages"

if LOCAL_SITE_PACKAGES.exists():
    sys.path.insert(0, str(LOCAL_SITE_PACKAGES))

from fastapi import FastAPI, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from prometheus_fastapi_instrumentator import Instrumentator

from config import STATIC_DIR
from database import init_db
from routers import auth, tasks


app = FastAPI(title="Task Manager API", version="1.0.0")
Instrumentator().instrument(app).expose(app, endpoint="/metrics")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(tasks.router)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.on_event("startup")
def startup_event() -> None:
    init_db()


@app.get("/healthz", status_code=status.HTTP_200_OK)
def healthz() -> dict:
    return {"status": "ok"}


@app.head("/healthz", status_code=status.HTTP_200_OK)
def healthz_head() -> Response:
    return Response(status_code=status.HTTP_200_OK)


@app.get("/", include_in_schema=False)
def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
