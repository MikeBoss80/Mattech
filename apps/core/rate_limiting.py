"""
Rate limiting utilities for public endpoints.

Provides a flexible, reusable rate limiting mechanism using Django's cache
framework. Supports multiple rate limit strategies (IP-based, session-based, etc.)
with configurable windows and thresholds.

Usage:
    from apps.core.rate_limiting import check_rate_limit, RateLimitExceeded
    
    allowed, remaining, retry_after = check_rate_limit(
        key="lead_capture:192.168.1.1",
        limit=5,
        window_seconds=3600
    )
    if not allowed:
        raise RateLimitExceeded(retry_after=retry_after)
"""

import logging
import time
from typing import Tuple, Optional
from django.core.cache import cache
from django.http import HttpRequest

logger = logging.getLogger(__name__)


class RateLimitExceeded(Exception):
    """Raised when rate limit is exceeded."""
    
    def __init__(self, retry_after: int, message: str = "Rate limit exceeded"):
        self.retry_after = retry_after
        self.message = message
        super().__init__(self.message)


def get_client_ip(request: HttpRequest) -> str:
    """
    Extract client IP address from request.
    
    Handles X-Forwarded-For header (proxies, load balancers) and falls back
    to REMOTE_ADDR for direct connections.
    
    Args:
        request: Django HttpRequest object
        
    Returns:
        str: Client IP address in dotted quad format
    """
    # Check for X-Forwarded-For (set by proxies/load balancers)
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        # Take first IP if multiple (format: "client_ip, proxy1_ip, proxy2_ip")
        ip = x_forwarded_for.split(',')[0].strip()
        return ip
    
    # Fallback to direct connection IP
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


def check_rate_limit(
    key: str,
    limit: int,
    window_seconds: int = 3600
) -> Tuple[bool, int, Optional[int]]:
    """
    Check if an action is within rate limit.
    
    Uses Django's cache to track request counts and timestamps within a time window.
    Stores (count, start_time) tuple to accurately enforce windows even after
    cache resets.
    
    Args:
        key: Unique identifier for rate limit bucket (e.g., "lead_capture:192.168.1.1")
        limit: Maximum requests allowed within window
        window_seconds: Time window in seconds (default: 1 hour)
        
    Returns:
        Tuple[bool, int, Optional[int]]:
            - allowed: True if request is within limit, False if exceeded
            - remaining: Number of remaining requests (0 if exceeded)
            - retry_after: Seconds until limit resets if exceeded, None otherwise
            
    Example:
        >>> allowed, remaining, retry_after = check_rate_limit(
        ...     "capture:ip:192.168.1.1",
        ...     limit=5,
        ...     window_seconds=3600
        ... )
        >>> if not allowed:
        ...     print(f"Try again in {retry_after} seconds")
    """
    try:
        current_time = time.time()
        cache_data = cache.get(key)
        
        # Initialize or get existing count and start_time
        if cache_data is None:
            count = 0
            start_time = current_time
        else:
            count, start_time = cache_data
        
        # Check if window has expired
        elapsed = current_time - start_time
        if elapsed >= window_seconds:
            # Window expired, reset counter
            count = 0
            start_time = current_time
        
        # Check if limit exceeded
        if count >= limit:
            # Calculate retry_after: how long until window expires
            retry_after = int(window_seconds - elapsed) + 1
            logger.warning(
                f"Rate limit exceeded for key={key} (count={count}, limit={limit})"
            )
            return False, 0, retry_after
        
        # Increment counter and store
        new_count = count + 1
        cache.set(key, (new_count, start_time), window_seconds)
        remaining = limit - new_count
        
        logger.debug(f"Rate limit check passed: key={key}, count={new_count}/{limit}, elapsed={elapsed:.1f}s")
        return True, remaining, None
        
    except Exception as e:
        # Fail open: allow request if cache is unavailable
        logger.error(f"Rate limit check failed for key={key}: {str(e)}")
        return True, limit - 1, None


def check_multi_rate_limits(
    checks: dict[str, Tuple[int, int]]
) -> Tuple[bool, dict, Optional[int]]:
    """
    Check multiple rate limits simultaneously.
    
    Useful when rate limiting by multiple dimensions (e.g., both IP and session).
    Fails if ANY limit is exceeded.
    
    Args:
        checks: Dictionary where key=cache_key, value=(limit, window_seconds)
                Example: {
                    "capture:ip:192.168.1.1": (5, 3600),
                    "capture:session:abc123": (3, 3600)
                }
    
    Returns:
        Tuple[bool, dict, Optional[int]]:
            - allowed: True only if ALL checks pass
            - details: Dictionary with results per check
            - retry_after: Min retry_after from all failed checks (if any)
            
    Example:
        >>> allowed, details, retry_after = check_multi_rate_limits({
        ...     "capture:ip:192.168.1.1": (5, 3600),
        ...     "capture:session:xyz": (3, 3600)
        ... })
        >>> if not allowed:
        ...     print(f"Try again in {retry_after} seconds")
    """
    details = {}
    min_retry_after = None
    
    for key, (limit, window) in checks.items():
        allowed, remaining, retry_after = check_rate_limit(key, limit, window)
        details[key] = {
            'allowed': allowed,
            'remaining': remaining,
            'retry_after': retry_after
        }
        
        if not allowed:
            if min_retry_after is None or (retry_after and retry_after < min_retry_after):
                min_retry_after = retry_after
    
    # All must pass
    all_allowed = all(detail['allowed'] for detail in details.values())
    
    return all_allowed, details, min_retry_after
