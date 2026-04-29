import hashlib
import json
import time
from collections.abc import Callable
from functools import wraps
from typing import Any

_cache: dict[str, tuple[float, Any]] = {}

DEFAULT_TTL = 300  # 5 minutes


def _make_key(prefix: str, args: tuple, kwargs: dict) -> str:
    raw = json.dumps({"a": [str(a) for a in args], "k": {k: str(v) for k, v in sorted(kwargs.items())}})
    return f"{prefix}:{hashlib.md5(raw.encode()).hexdigest()}"


def cached(ttl: int = DEFAULT_TTL):
    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        async def wrapper(*args, **kwargs):
            key = _make_key(f"{fn.__module__}.{fn.__qualname__}", args, kwargs)
            now = time.time()
            if key in _cache:
                expires, value = _cache[key]
                if now < expires:
                    return value
            result = await fn(*args, **kwargs)
            _cache[key] = (now + ttl, result)
            return result
        return wrapper
    return decorator


def clear_cache():
    _cache.clear()
