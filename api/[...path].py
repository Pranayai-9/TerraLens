"""Vercel Serverless Function catch-all entrypoint for TerraLens FastAPI backend."""

from backend.main import app

__all__ = ["app"]
