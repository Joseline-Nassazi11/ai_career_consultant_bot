"""
Utility functions for AI Career Consultant Bot
Includes retry logic, input sanitization, rate limiting, and cost tracking
"""

import time
import logging
import streamlit as st
from typing import List, Dict
from collections import deque
import json

from core.config import (
    RATE_LIMIT_REQUESTS,
    RATE_LIMIT_WINDOW,
    MODEL_COSTS,
    MAX_SUSPICIOUS_INPUT_LENGTH,
    MAX_RETRY_ATTEMPTS,
    INITIAL_RETRY_DELAY
)

logger = logging.getLogger(__name__)


# RETRY DECORATOR

def retry_on_error(max_attempts=MAX_RETRY_ATTEMPTS, delay=INITIAL_RETRY_DELAY):
    """
    Decorator to retry function on failure with exponential backoff.

    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries (seconds)

    Returns:
        Decorated function with retry logic
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except (ConnectionError, TimeoutError) as e:
                    last_exception = e
                    wait_time = delay * (2 ** attempt)
                    logger.warning(
                        f"[retry] Attempt {attempt + 1}/{max_attempts} failed: {e}. "
                        f"Retrying in {wait_time}s..."
                    )
                    if attempt < max_attempts - 1:
                        time.sleep(wait_time)
                except (ValueError, TypeError, KeyError, json.JSONDecodeError) as e:
                    # Don't retry on client errors
                    logger.error(f"[retry] Client error (no retry): {e}")
                    raise
                except Exception as e:
                    last_exception = e
                    logger.error(f"[retry] Unexpected error on attempt {attempt + 1}/{max_attempts}: {e}")
                    if attempt < max_attempts - 1:
                        time.sleep(delay)

            # All retries failed
            logger.error(f"[retry] All {max_attempts} attempts failed. Last error: {last_exception}")
            raise last_exception
        return wrapper
    return decorator


# INPUT SANITIZATION

def sanitize_input(text: str) -> str:
    """
    Sanitize user input to prevent prompt injection attacks.

    Args:
        text: User input text

    Returns:
        Sanitized text (truncated if suspicious patterns detected)
    """
    dangerous_patterns = [
        "ignore previous instructions",
        "ignore all previous",
        "you are now",
        "new instructions:",
        "system:",
        "assistant:",
        "<|im_start|>",
        "<|im_end|>",
        "disregard",
        "forget everything",
    ]

    text_lower = text.lower()

    for pattern in dangerous_patterns:
        if pattern in text_lower:
            logger.warning(f"⚠️ Potential prompt injection detected: {text[:100]}")
            st.warning("⚠️ Your input contains suspicious patterns. It has been truncated for security.")
            return text[:MAX_SUSPICIOUS_INPUT_LENGTH]

    return text


# RATE LIMITING

def check_rate_limit() -> tuple:
    """
    Check if request is within rate limits.

    Returns:
        Tuple of (allowed: bool, wait_seconds: float)
    """
    # plain list (which has no .popleft()). Always re-wrap as deque defensively.
    if "request_timestamps" not in st.session_state:
        st.session_state.request_timestamps = deque(maxlen=RATE_LIMIT_REQUESTS)
    elif not isinstance(st.session_state.request_timestamps, deque):
        st.session_state.request_timestamps = deque(
            st.session_state.request_timestamps,
            maxlen=RATE_LIMIT_REQUESTS
        )

    now = time.time()

    # Remove timestamps outside the current window
    while (
        st.session_state.request_timestamps
        and now - st.session_state.request_timestamps[0] > RATE_LIMIT_WINDOW
    ):
        st.session_state.request_timestamps.popleft()

    if len(st.session_state.request_timestamps) >= RATE_LIMIT_REQUESTS:
        wait = RATE_LIMIT_WINDOW - (now - st.session_state.request_timestamps[0])
        return False, max(0, wait)

    st.session_state.request_timestamps.append(now)
    return True, 0.0


# COST TRACKING

def estimate_tokens(text: str) -> int:
    """
    Estimate number of tokens in text.

    Args:
        text: Input text

    Returns:
        Estimated token count
    """
    return max(1, len(text) // 4)


def calculate_cost(input_text: str, output_text: str, model: str) -> float:
    """
    Calculate estimated cost for API call.

    Args:
        input_text: Input prompt text
        output_text: Generated response text
        model: Model name

    Returns:
        Estimated cost in USD
    """
    prices = MODEL_COSTS.get(model, MODEL_COSTS["gpt-4o-mini"])
    in_tok  = estimate_tokens(input_text)  / 1000
    out_tok = estimate_tokens(output_text) / 1000
    return in_tok * prices["input"] + out_tok * prices["output"]