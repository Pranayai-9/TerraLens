"""Vercel Serverless Function entrypoint for TerraLens FastAPI backend."""

from backend.main import app

__all__ = ["app"]
