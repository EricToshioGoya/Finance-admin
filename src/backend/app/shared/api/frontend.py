"""Serves the built web app from the API origin (single origin, ADR-0009)."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


def mount_frontend(app: FastAPI, dist: Path) -> None:
    index = dist / "index.html"
    if not index.is_file():
        raise RuntimeError(f"Frontend build not found: {index}")
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    # HEAD answers like GET without a body (RFC 9110), e.g. for uptime checks.
    @app.api_route("/{path:path}", methods=["GET", "HEAD"], include_in_schema=False)
    async def spa(path: str) -> FileResponse:
        # Unknown /api paths stay 404 instead of returning the SPA.
        if path.startswith("api/"):
            raise HTTPException(status_code=404)
        return FileResponse(index)
