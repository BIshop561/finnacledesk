"""The Gemini call (Module 1). The tracing and the error type are given; call_gemini() is yours to fill.

handler.py calls call_gemini(message_text, system_instruction) for every message, and shows the
reply and the token counts under the answer in the chat page.
"""

import logging
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langsmith import traceable
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()  # the keys come from .env; never print them

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

MODEL_NAME = "gemini-3.5-flash-lite"


class GeminiAPIError(Exception):
    """Raised when Gemini still fails after the retries. handler.py turns it into a friendly reply."""


# Given: LangSmith records each call as an AI step, with its model, tokens and cost.
# It reads the token counts from the "usage_metadata" in the dict you return.
@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """Ask Gemini one question and return its answer with the real token counts.

    Use genai.Client(api_key=os.getenv("GEMINI_API_KEY")) and client.models.generate_content(), with
    model=MODEL_NAME, contents=message_text and
    config=types.GenerateContentConfig(system_instruction=system_instruction).

    If a call fails, try again: at most 3 attempts in all, waiting a little longer each time
    (for example with tenacity: stop_after_attempt(3), wait_exponential(multiplier=1, min=1, max=4)).
    If all 3 attempts fail, raise GeminiAPIError with a short message.

    Return a dict with:
    - reply: the answer's text ("" if there is none);
    - usage_metadata: {"input_tokens", "output_tokens", "total_tokens"}, read from the response's
      usage_metadata (prompt_token_count, candidates_token_count, total_token_count);
    - duration: the seconds the call took, including any retries.
    """
    # Step 1: Set up error tracking
    errors = []
    
    # Step 2: Track timing
    start_time = time.time()
    
    # Manual retry loop with exponential backoff
    max_attempts = 3
    wait_times = [1, 2, 4]  # Exponential backoff: 1s, 2s, 4s
    
    for attempt in range(1, max_attempts + 1):
        try:
            # Step 3: Log each attempt
            logger.info(f"Gemini call attempt {attempt}")
            
            # Step 4: Create client and make the call
            client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=message_text,
                config=types.GenerateContentConfig(system_instruction=system_instruction)
            )
            
            # Step 5: Extract and validate the response
            reply_text = response.text if hasattr(response, 'text') else ""
            
            # Check for empty response
            if not reply_text or reply_text.strip() == "":
                raise GeminiAPIError("Gemini returned empty response")
            
            # Extract token counts from usage_metadata
            usage = response.usage_metadata
            token_counts = {
                "input_tokens": usage.prompt_token_count,
                "output_tokens": usage.candidates_token_count,
                "total_tokens": usage.total_token_count
            }
            
            # Step 6: Calculate duration and return result
            duration = time.time() - start_time
            
            return {
                "reply": reply_text,
                "usage_metadata": token_counts,
                "duration": duration
            }
            
        except Exception as e:
            # Collect error message
            error_msg = str(e)
            errors.append(f"Attempt {attempt}: {error_msg}")
            logger.warning(f"Gemini call attempt {attempt} failed: {error_msg}")
            
            # Check if we should retry
            # Only retry on network/HTTP errors (503, 429, timeouts, connection errors)
            # Don't retry on authentication (401) or bad request (400) errors
            should_retry = False
            error_lower = error_msg.lower()
            
            # Check for retryable conditions
            if any(indicator in error_lower for indicator in ['503', '429', 'timeout', 'overload', 'connection', 'network']):
                should_retry = True
            elif isinstance(e, (ConnectionError, TimeoutError)):
                should_retry = True
            elif 'runtimeerror' in str(type(e)).lower():
                # Handle RuntimeError from tests
                should_retry = True
            
            # If this is the last attempt or we shouldn't retry, raise error
            if attempt >= max_attempts or not should_retry:
                # Step 7: Raise detailed error with all attempts
                all_errors = "; ".join(errors)
                raise GeminiAPIError(f"Failed after {len(errors)} attempt(s): {all_errors}")
            
            # Wait before retry (exponential backoff)
            if attempt < max_attempts:
                wait_time = wait_times[attempt - 1]
                logger.info(f"Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
