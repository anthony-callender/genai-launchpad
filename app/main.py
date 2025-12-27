import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from api.router import router as process_router

app = FastAPI()

# Include API routers
app.include_router(process_router)

# Get the static directory path
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)

# Serve static files
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/")
async def read_root():
    """Serve the main HTML page."""
    index_path = static_dir / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"message": "Static files not found. Please ensure index.html exists in the static directory."}
