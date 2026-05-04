"""OpenAI chat completions (openai==1.29.0 module client) with retries."""

from __future__ import annotations

import openai
from openai._exceptions import APIConnectionError, RateLimitError
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential


@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=2, max=45),
    retry=retry_if_exception_type((RateLimitError, APIConnectionError)),
    reraise=True,
)
def chat_completions_create(**kwargs):
    return openai.chat.completions.create(**kwargs)
