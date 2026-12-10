"""Vercel Serverless Function entrypoint with ASGI path restoration for TerraLens."""

from urllib.parse import parse_qs, urlencode

from backend.main import app as fastapi_app


async def app(scope, receive, send):
    """Restore original /api/... path from ?__path= rewrite query param before calling FastAPI."""
    if scope.get("type") == "http":
        raw_qs = scope.get("query_string", b"").decode("utf-8")
        params = parse_qs(raw_qs, keep_blank_values=True)
        if "__path" in params and params["__path"]:
            target_path = params.pop("__path")[0]
            if not target_path.startswith("/"):
                target_path = "/" + target_path
            new_qs = urlencode(params, doseq=True).encode("utf-8")
            scope = {**scope, "path": target_path, "raw_path": target_path.encode("utf-8"), "query_string": new_qs}
    await fastapi_app(scope, receive, send)
