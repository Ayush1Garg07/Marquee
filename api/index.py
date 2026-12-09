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

os.environ["VERCEL"] = "1"

# Always define app at top level (required by Vercel static analysis)
app = FastAPI()

def _load_server():
    try:
        from server import app as server_app
        return server_app, None
    except Exception as e:
        return None, {
            "error": "Failed to import backend server",
            "exception": str(e),
            "traceback": traceback.format_exc(),
            "backend_dir": str(backend_dir),
            "backend_exists": backend_dir.exists(),
            "backend_files": [f.name for f in backend_dir.iterdir()] if backend_dir.exists() else []
        }

_server_app, _import_error = _load_server()

if _server_app is not None:
    # Use the real server app
    app = _server_app
else:
    # Fallback: return debug info
    @app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"])
    async def debug_error(path: str):
        return JSONResponse(_import_error, status_code=500)

handler = app
