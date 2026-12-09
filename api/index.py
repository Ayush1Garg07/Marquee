"""
Vercel serverless function entry point for FastAPI backend
"""
import sys
import os
import traceback
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

# Set production environment flag
os.environ["VERCEL"] = "1"

try:
    from server import app
    handler = app
except Exception as e:
    # Return the import error as JSON so we can debug it
    from fastapi import FastAPI
    from fastapi.responses import JSONResponse

    app = FastAPI()
    error_detail = {
        "error": "Failed to import backend server",
        "exception": str(e),
        "traceback": traceback.format_exc(),
        "backend_dir": str(backend_dir),
        "backend_exists": backend_dir.exists(),
        "sys_path": sys.path[:5],
        "backend_files": [f.name for f in backend_dir.iterdir()] if backend_dir.exists() else []
    }

    @app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
    async def catch_all(path: str):
        return JSONResponse(error_detail, status_code=500)

    handler = app
