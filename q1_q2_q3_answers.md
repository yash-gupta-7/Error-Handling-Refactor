# Exception Handling Quiz & Exercises

## Q1 — Conceptual: The `try...except...else...finally` Execution Flow

### Complete Execution Flow

The `try...except...else...finally` structure in Python establishes a robust sequence for handling code that might fail, providing explicit mechanisms for reacting to both success and failure states, as well as guaranteeing cleanup operations.

Here is exactly when each block executes:

1.  **`try` block:** This contains the core code that might raise an exception. It is executed first, line by line.
    *   *If an exception happens here*, Python immediately stops executing the `try` block and starts looking for a matching `except` block.
    *   *If no exception happens here*, the `try` block completes successfully.

2.  **`except` block(s):** This block executes **only if** an exception (that matches the type specified in the `except` statement) is raised anywhere inside the `try` block. It acts as the "error handler" or recovery mechanism.

3.  **`else` block:** This block executes **only if** the `try` block completed its entire execution successfully (meaning *no* exceptions were raised).
    *   *Why use it?* It is best practice to keep the `try` block as small as possible. The `else` block should contain operations that *must* happen if the risky code succeeded, but shouldn't themselves be caught by the preceding `except` handlers if they fail.

4.  **`finally` block:** This block executes **always**. It executes if the `try` succeeded, if the `try` failed and was caught by an `except`, or even if the `try` failed and *wasn't* caught. It executes right before the function returns or the unhandled error bubbles up.
    *   *Why use it?* It is almost exclusively used for cleaning up resources, like closing open file handles, database connections, or network sockets, guaranteeing they are released regardless of what happened.

### What happens if an exception occurs inside the `else` block?
If an exception occurs inside the `else` block, **it is NOT caught by the preceding `except` blocks**. The `except` blocks are strictly bound to errors originating inside the `try` block. Instead, the exception will immediately bubble up the call stack unless another enclosing `try...except` wrapper exists. However, the `finally` block **will still execute** before the error completely crashes the program or function.

### Code Example

```python
def read_and_divide(filename):
    f = None
    try:
        # 1. Start execution here (Risky code)
        print("TRY: Opening file and attempting division...")
        f = open(filename, 'r')
        content = f.read().strip()
        num = int(content)
        result = 100 / num
        
    except (ValueError, ZeroDivisionError) as e:
        # 2. Executes ONLY if there's a problem reading/parsing/dividing
        print(f"EXCEPT: Caught an error! Details: {e}")
        
    except FileNotFoundError:
        # 2. Executes ONLY if file doesn't exist
        print("EXCEPT: File was not found.")
        
    else:
        # 3. Executes ONLY if all 'try' code succeeded
        print(f"ELSE: Success! The result is {result}.")
        # (If an error occurs here, it is not caught by the excepts above!)
        
    finally:
        # 4. ALWAYS executes, ensuring cleanup
        print("FINALLY: Cleaning up resources...")
        if f:
            f.close()
            print("FINALLY: File explicitly closed.")

# Testing the flow:
print("--- Test 1: Successful Scenario ---")
# Assume 'good.txt' contains '25'
# read_and_divide('good.txt') 

print("\n--- Test 2: Error Scenario ---")
# Assume 'zero.txt' contains '0'
# read_and_divide('zero.txt')
```

---

## Q2 — Coding: `safe_json_load`

Here is the implementation satisfying the requirements to safely parse JSON from a file, returning the dictionary directly or `None` on explicit failures.

```python
import json
import logging

# Set up logging for the project
logging.basicConfig(
    filename='json_parser.log', 
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def safe_json_load(filepath):
    """
    Safely load and parse a JSON file into a Python dictionary.

    Args:
        filepath (str or Path): The path to the JSON file.

    Returns:
        dict: The parsed dictionary if successful.
        None: If the file was not found, there was a parsing error, 
              or a permission/OS error occurred.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
    except FileNotFoundError as e:
        logging.error(f"Failed to find file at '{filepath}': {e}")
        return None
        
    except json.JSONDecodeError as e:
        logging.error(f"Malformed JSON data inside '{filepath}': {e}")
        return None
        
    except PermissionError as e:
        logging.error(f"Permission denied accessing '{filepath}': {e}")
        return None
        
    except Exception as e:
        # A catch-all for robust defensive programming 
        # (e.g., if a directory path is provided instead of a file)
        logging.error(f"Unexpected error parsing JSON from '{filepath}': {e}")
        return None
        
    else:
        # Code reaches here only on complete success
        return data

# --- Test Usage ---
# result = safe_json_load("config.json")
# if result:
#     print("Parsed successfully!")
# else:
#     print("Parsing failed. Check json_parser.log for details.")
```

---

## Q3 — Debug / Analyze: Fixing `process_data`

### The Original (Flawed) Code
```python
def process_data(data_list):
    results = []
    for item in data_list:
        try:
            value = int(item)
            results.append(value * 2)
        except:
            print("Error occurred")
            continue
        finally:
            return results
    return results
```

### The Three Critical Issues

1.  **Bare `except:`**: Using a bare `except:` is dangerous because it catches *everything*, including system-critical exceptions like `SystemExit` (when the program tries to close) or `KeyboardInterrupt` (when the user presses Ctrl+C). This makes the program nearly impossible to kill gracefully.
2.  **`return` inside `finally`**: The `finally` block executes unconditionally at the end of every `try` cycle. Because the `return results` statement was placed inside the loop's `finally` block, **the loop will always terminate on its very first iteration**. `finally` inside loops should never utilize `return` or `break` unless explicitly exiting the entire loop intentionally on all branches.
3.  **Uninformative Error Messages**: `print("Error occurred")` gives no context. If `data_list` contains a string like `"apple"`, the function fails silently to the console with useless feedback, and nobody knows if memory failed or parsing failed.

### The Corrected Design

Here is the fixed version. It restricts exceptions exclusively to variable parsing (`ValueError`, `TypeError`), outputs specifics about the failure, and properly scopes the return payload so the loop actually completes processing valid segments.

```python
import logging

def process_data(data_list):
    """
    Processes a list by attempting to integer-cast and double each element.
    Skips invalid elements cleanly.
    """
    results = []
    
    for item in data_list:
        try:
            value = int(item)
            
        # FIX 1: No bare excepts! Catch specifically what can fail during casting.
        # (TypeError handles None or complex shapes, ValueError handles non-numeric strings)
        except (ValueError, TypeError) as e:
            
            # FIX 3: Informative error message using the explicit exception.
            logging.error(f"Failed to process item '{item}': {e}. Skipping.")
            # Note: The `continue` here isn't strictly necessary since nothing 
            # is beneath this block inside the loop, but it's fine defensively.
            continue
            
        else:
            # Append in the 'else' block because it relies on the 'try' succeeding!
            results.append(value * 2)
            
        # FIX 2: Removed the `finally` block entirely. 
        # The return statement should only execute after the loop finishes entirely.

    # Only return after the FOR loop has traversed all items
    return results

# --- Test Usage ---
# data = [1, "2", "apple", 4]
# print(process_data(data)) 
# Output: [2, 4, 8] (and an error logged for "apple")
```
