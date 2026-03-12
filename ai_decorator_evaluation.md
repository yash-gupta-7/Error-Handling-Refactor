# AI Retry Decorator Evaluation

## 1. Exact Prompt Used
*"Write a Python decorator called `@retry(max_attempts=3, delay=1)` that automatically retries a function if it raises an exception, with exponential backoff."*

## 2. AI-Generated Code

```python
import functools
import time

def retry(max_attempts=3, delay=1):
    def decorator_retry(func):
        @functools.wraps(func)
        def wrapper_retry(*args, **kwargs):
            attempts = 0
            current_delay = delay
            
            while attempts < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempts += 1
                    if attempts == max_attempts:
                        raise
                    time.sleep(current_delay)
                    current_delay *= 2  # Exponential backoff
        return wrapper_retry
    return decorator_retry
```

## 3. Test Usage 
(Script is executable in `ai_retry_decorator.py`)

```python
import random

@retry(max_attempts=3, delay=1)
def unreliable_function():
    """ simulating high failure rates """
    prob = random.random()
    if prob < 0.5:
        raise ValueError(f"Random failure occurred (Probability was {prob:.2f})")
    
    return f"Success! (Probability was {prob:.2f})"
```

## 4. Critical Evaluation

The AI successfully generated a basic, functional exponential backoff retry decorator. However, evaluating it against production-ready standards reveals several missing features.

**Strengths:**
*   **Metadata Preservation:** It correctly utilizes `functools.wraps`. This is crucial because decorators often strip away the original function's `__name__` and `__doc__` string inside the wrapping process, which breaks debuggers and logging tools.
*   **Backoff Logic:** It properly multiplies the `current_delay` loop variable iteratively, resulting in mathematically sound exponential delays (1s, 2s, 4s...).

**Weaknesses and Areas for Improvement:**
*   **Indiscriminate Exception Catching:** The most glaring flaw is catching a bare `Exception as e`. This treats an expected network timeout the exact same way it treats a critical syntax `TypeError` or an `AttributeError`. A robust decorator should accept an argument like `exceptions=(ConnectionError, Timeout)` so developers can whitelist *which* exact exceptions map to retryable network/I/O events versus fatal logic errors that should crash immediately.
*   **No Jitter:** In high-concurrency systems, multiple microservices failing at the exact same moment and retrying on exact exponential intervals creates "thundering herd" patterns where they repeatedly crash each other at synchronized `1s, 2s, 4s` marks. The delay calculation needs a `random.uniform()` "jitter" modifier.
*   **Logging Visibility:** The base generated code failed silently before crashing on the last attempt. I had to manually augment the output with explicit `print` statements to see it working. It needs native Python `logging.warning()` integration showing attempt counts and stack traces during intermediate failures.
