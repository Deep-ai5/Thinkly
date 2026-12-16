"""Application entry point.

    python -m app.main            # or: uvicorn app.main:app --reload
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from . import config, db
from .api import router
from .seed import seed

app = FastAPI(
    title="Cognify",
    description="A tutor that proves where a student went wrong, and will not give the answer.",
    version="1.0.0",
)

app.include_router(router)


@app.on_event("startup")
def _startup() -> None:
    db.init_db()
    seed()


# The UI is plain files: no build step, no bundler, no node_modules.
if config.UI_DIR.exists():
    app.mount("/", StaticFiles(directory=str(config.UI_DIR), html=True), name="ui")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=False)
