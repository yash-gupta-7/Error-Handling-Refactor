import functools
import time
import random

def retry(max_attempts=3, delay=1):
    """
    A decorator that automatically retries a function if it raises an exception,
    with an exponential backoff strategy between attempts.
    """
    def decorator_retry(func):
        @functools.wraps(func)
        def wrapper_retry(*args, **kwargs):
            attempts = 0
            current_delay = delay
            
            while attempts < max_attempts:
                try:
                    # Attempt to call the decorated function
                    return func(*args, **kwargs)
                except Exception as e:
                    attempts += 1
                    
                    if attempts == max_attempts:
                        print(f"[FAIL] {func.__name__} failed permanently after {max_attempts} attempts: {e}")
                        raise # Re-raise the exception if out of attempts
                        
                    print(f"[RETRY] {func.__name__} failed (Attempt {attempts}/{max_attempts}): {e}. Retrying in {current_delay}s...")
                    time.sleep(current_delay)
                    
                    # Exponential backoff (multiply the delay by 2 for the next attempt)
                    current_delay *= 2
                    
        return wrapper_retry
    return decorator_retry


# --- Testing the Decorator ---

@retry(max_attempts=3, delay=1)
def unreliable_function():
    """ simulating high failure rates """
    prob = random.random()
    if prob < 0.5:
        raise ValueError(f"Random failure occurred (Probability was {prob:.2f})")
    
    return f"Success! (Probability was {prob:.2f})"


if __name__ == "__main__":
    print("Testing @retry decorator...")
    try:
        result = unreliable_function()
        print(f"Final Result: {result}")
    except Exception as final_e:
        print(f"Operation aborted. Final Exception: {final_e}")
