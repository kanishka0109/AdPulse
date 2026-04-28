"""FastAPI application factory.

Run: `uvicorn chatbot.api.server:app --port 8000`
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from chatbot.api.routes import register_routes
from chatbot.config import load_chatbot_config


def create_app() -> FastAPI:
    cfg = load_chatbot_config()
    app = FastAPI(title="AdPulse Analyst", version="1.0.0")
    cors_origins = cfg.get("api", {}).get("cors_origins", ["*"])
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_routes(app)
    return app


app = create_app()
