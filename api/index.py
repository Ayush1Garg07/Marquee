"""
Vercel serverless function entry point for FastAPI backend
"""
import sys
import os
import traceback
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import JSONResponse

# Add backend directory to Python path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

# Set production environment flag
os.environ["VERCEL"] = "1"

_import_error = None

try:
    from server import app as _server_app
    app = _server_app
except Exception as e:
    _import_error = {
        "error": "Failed to import backend server",
        "exception": str(e),
        "traceback": traceback.format_exc(),
        "backend_dir": str(backend_dir),
        "backend_exists": backend_dir.exists(),
        "backend_files": [f.name for f in backend_dir.iterdir()] if backend_dir.exists() else []
    }
    app = FastAPI()

    @app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
    async def debug_error(path: str):
        return JSONResponse(_import_error, status_code=500)

handler = app
