import json
import logging

# Configure logging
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
        logging.error(f"Unexpected error parsing JSON from '{filepath}': {e}")
        return None
        
    else:
        return data


def process_data(data_list):
    """
    Processes a list by attempting to integer-cast and double each element.
    Skips invalid elements cleanly.
    """
    results = []
    
    for item in data_list:
        try:
            value = int(item)
            
        # FIX 1: Catch specifically what can fail during casting.
        except (ValueError, TypeError) as e:
            # FIX 3: Informative error message using the explicit exception.
            logging.error(f"Failed to process item '{item}': {e}. Skipping.")
            continue
            
        else:
            # Append in the 'else' block because it relies on the 'try' succeeding!
            results.append(value * 2)
            
        # FIX 2: Removed the `finally` block entirely from the inside of the loop.

    return results


if __name__ == "__main__":
    # Test safe_json_load
    print("Testing safe_json_load:")
    # Assuming 'processing_report.json' exists from the previous task
    working_data = safe_json_load("processing_report.json")
    print(f"Success reading processing_report.json: {working_data is not None}")
    
    bad_data = safe_json_load("does_not_exist.json")
    print(f"Success reading does_not_exist.json: {bad_data is not None}")
    
    # Test process_data
    print("\nTesting process_data:")
    test_list = [1, "2", "apple", 4, None]
    results = process_data(test_list)
    print(f"Input: {test_list}")
    print(f"Output: {results}")
    print("Check json_parser.log for the skipped items.")
