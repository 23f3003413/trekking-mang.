
import os
import json
import hashlib

import redis
from redis.exceptions import RedisError


# Separate Redis database from Celery (which uses database 0).
redis_client = redis.Redis.from_url(
    os.environ.get(
        "REDIS_CACHE_URL",
        "redis://localhost:6379/1"
    ),
    decode_responses=True,
    socket_connect_timeout=1
)

# Cache duration: 60 seconds.
CACHE_TTL = 60


def make_trek_cache_key(filters):
    """Create a unique key for each trek filter combination."""

    filter_string = json.dumps(
        sorted(filters.items()),
        separators=(",", ":")
    )

    filter_hash = hashlib.md5(
        filter_string.encode()
    ).hexdigest()

    return f"trek_list:{filter_hash}"


def get_cached_data(key):
    """Retrieve cached data from Redis."""

    try:
        cached_data = redis_client.get(key)

        if cached_data is not None:
            print(f"Redis cache HIT: {key}")
            return json.loads(cached_data)

        print(f"Redis cache MISS: {key}")
        return None

    except (RedisError, json.JSONDecodeError) as error:
        print(f"Redis cache read error: {error}")
        return None


def set_cached_data(key, data):
    """Store data in Redis with expiry."""

    try:
        redis_client.setex(
            key,
            CACHE_TTL,
            json.dumps(data)
        )
    except (RedisError, TypeError) as error:
        print(f"Redis cache write error: {error}")


def invalidate_trek_cache():
    """Remove all cached trek listings."""

    try:
        keys = list(
            redis_client.scan_iter(match="trek_list:*")
        )

        if keys:
            redis_client.delete(*keys)

        print(f"Invalidated {len(keys)} trek cache entries")

    except RedisError as error:
        print(f"Redis cache invalidation error: {error}")
