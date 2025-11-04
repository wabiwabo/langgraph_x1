"""
Redis-based caching for responses and state.
"""
from typing import Optional, Any
import json
import redis
from config import settings
from datetime import timedelta


class RedisCache:
    """Redis cache manager."""

    def __init__(self):
        """Initialize Redis connection."""
        self.client = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            db=settings.redis_db,
            decode_responses=True
        )

    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None
        """
        try:
            value = self.client.get(key)
            return json.loads(value) if value else None
        except Exception:
            return None

    def set(
        self,
        key: str,
        value: Any,
        ttl: int = 3600
    ) -> bool:
        """
        Set value in cache.

        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds

        Returns:
            Success status
        """
        try:
            serialized = json.dumps(value)
            self.client.setex(key, ttl, serialized)
            return True
        except Exception:
            return False

    def delete(self, key: str) -> bool:
        """
        Delete key from cache.

        Args:
            key: Cache key

        Returns:
            Success status
        """
        try:
            self.client.delete(key)
            return True
        except Exception:
            return False

    def exists(self, key: str) -> bool:
        """
        Check if key exists.

        Args:
            key: Cache key

        Returns:
            True if key exists
        """
        return bool(self.client.exists(key))

    def get_or_set(
        self,
        key: str,
        factory,
        ttl: int = 3600
    ) -> Any:
        """
        Get from cache or compute and cache.

        Args:
            key: Cache key
            factory: Callable to compute value if not cached
            ttl: Time to live in seconds

        Returns:
            Cached or computed value
        """
        value = self.get(key)
        if value is not None:
            return value

        computed_value = factory()
        self.set(key, computed_value, ttl)
        return computed_value


class ResponseCache:
    """Specialized cache for chatbot responses."""

    def __init__(self, redis_cache: RedisCache = None):
        """
        Initialize response cache.

        Args:
            redis_cache: Redis cache instance
        """
        self.cache = redis_cache or RedisCache()
        self.default_ttl = 3600  # 1 hour

    def _make_key(self, user_id: str, message: str) -> str:
        """Create cache key from user and message."""
        import hashlib
        message_hash = hashlib.md5(message.encode()).hexdigest()
        return f"response:{user_id}:{message_hash}"

    def get_response(
        self,
        user_id: str,
        message: str
    ) -> Optional[dict]:
        """
        Get cached response.

        Args:
            user_id: User identifier
            message: User message

        Returns:
            Cached response or None
        """
        key = self._make_key(user_id, message)
        return self.cache.get(key)

    def cache_response(
        self,
        user_id: str,
        message: str,
        response: dict,
        ttl: int = None
    ) -> bool:
        """
        Cache a response.

        Args:
            user_id: User identifier
            message: User message
            response: Response to cache
            ttl: Time to live

        Returns:
            Success status
        """
        key = self._make_key(user_id, message)
        return self.cache.set(key, response, ttl or self.default_ttl)

    def invalidate_user_cache(self, user_id: str) -> int:
        """
        Invalidate all cached responses for a user.

        Args:
            user_id: User identifier

        Returns:
            Number of keys deleted
        """
        pattern = f"response:{user_id}:*"
        keys = self.cache.client.keys(pattern)
        if keys:
            return self.cache.client.delete(*keys)
        return 0


# Global cache instances
redis_cache = RedisCache()
response_cache = ResponseCache(redis_cache)
