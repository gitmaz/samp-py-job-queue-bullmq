from __future__ import annotations

import os


def env(name: str, default: str | None = None) -> str | None:
    v = os.getenv(name)
    if v is None or v == "":
        return default
    return v


PORT = int(env("PORT", "3000") or "3000")
REDIS_URL = env("REDIS_URL", None)
