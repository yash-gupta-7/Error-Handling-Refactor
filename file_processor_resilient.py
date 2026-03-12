import csv
import json
import logging
import time
import traceback
from pathlib import Path


# Configure logging
logging.basicConfig(
    filename='resilient_processor.log',
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def process_file(file_path):
    """
    Parses a CSV file and calculates basic aggregates.
    Raises ValueError for bad formatting, empty lists, etc.
    Raises PermissionError or similar OS errors depending on the file state.
    """
    aggregates = {"total": 0, "count": 0}
    
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        # Check if empty (or just headers)
        if not reader.fieldnames:
            raise ValueError("File is empty or missing headers.")
            
        rows_processed = 0
        for row in reader:
            # Suppose we expect a 'value' column
            if 'value' not in row:
                raise KeyError("Missing required column 'value'.")
            
            try:
                val = float(row['value'])
            except ValueError:
                raise ValueError(f"Invalid value format in row {rows_processed + 1}: {row['value']}")
                
            aggregates['total'] += val
            aggregates['count'] += 1
            rows_processed += 1
            
        if aggregates['count'] == 0:
            raise ValueError("File contains headers but no valid data rows.")
            
        aggregates['average'] = aggregates['total'] / aggregates['count']
        
    return aggregates


def main():
    target_dir = Path("test_data")
    
    # Initialize report structure
    report = {
        "files_processed": 0,
        "files_failed": 0,
        "successful_files": [],
        "error_details": {}
    }
    
    # Ensure directory exists, just in case
    if not target_dir.exists():
        print(f"Directory {target_dir} not found. Please create it and add some CSV files.")
        return

    csv_files = list(target_dir.glob("*.csv"))
    
    if not csv_files:
        print(f"No CSV files found in {target_dir}")
        
    print(f"Starting resilient processing of {len(csv_files)} files...\n")
    
    for file_path in csv_files:
        filename = file_path.name
        max_retries = 3
        retry_count = 0
        success = False
        
        while retry_count <= max_retries and not success:
            try:
                print(f"Processing {filename} (Attempt {retry_count + 1})...")
                aggregates = process_file(file_path)
                
                # If we get here, it succeeded
                report["files_processed"] += 1
                report["successful_files"].append({
                    "file": filename,
                    "results": aggregates
                })
                print(f"  [✓] Successfully processed {filename}.")
                success = True
                
            except PermissionError as e:
                retry_count += 1
                print(f"  [!] PermissionError encountered. Retrying {retry_count}/{max_retries}...")
                if retry_count <= max_retries:
                    time.sleep(1)
                else:
                    # Max retries exceeded
                    report["files_failed"] += 1
                    error_msg = f"Failed after {max_retries} retries. Error: {str(e)}"
                    report["error_details"][filename] = error_msg
                    
                    logging.error(f"[{filename}] {error_msg}")
                    logging.error(traceback.format_exc())
                    print(f"  [✗] Max retries reached for {filename}. Skipping.")
                    
            except Exception as e:
                # Catch Corrupted, Empty, Wrong format, etc.
                report["files_failed"] += 1
                report["error_details"][filename] = str(e)
                
                # Log traceback
                logging.error(f"Failed to process {filename}: {str(e)}")
                logging.error(traceback.format_exc())
                
                print(f"  [✗] Error processing {filename}: {e}. Skipping.")
                # We do NOT retry for non-PermissionError exceptions
                break
                
    # Save the report
    report_file = Path("processing_report.json")
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=4)
        
    print(f"\nProcessing complete!")
    print(f"Processed: {report['files_processed']}")
    print(f"Failed: {report['files_failed']}")
    print(f"Report saved to {report_file}")

if __name__ == "__main__":
    main()
