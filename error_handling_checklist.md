# Error Handling Checklist

This document details the exception handling strategies implemented in three programs from Days 7–10, adhering to bulletproof requirements with `try`, `except`, `else`, `finally`, specific exceptions, and internal logging.

## 1. Student Admission Decision System (`entrance_form.py`)

*   **Exceptions Caught:**
    *   `ValueError`: For invalid data types (e.g., string instead of int for score) or values outside acceptable ranges (e.g., GPA > 10.0 or score > 100).
    *   `Exception`: A generic catch-all for any other unforeseen errors during execution.
*   **Recovery Action:** The program uses a `while True` loop to continuously prompt the user for input until a valid set of criteria is provided. If an error is caught, the loop simply continues to the next iteration. `else` is used to trigger processing only when inputs are clean, and `finally` runs unconditionally after an attempt.
*   **What the User Sees:** A user-friendly message such as `[!] Invalid Input: \nEntrance score must be between 0 and 100.\n Please try again.` No ugly tracebacks are presented.
*   **What Gets Logged Internally:**
    *   Errors are logged to a file named `entrance_form_errors.log`.
    *   Format: `[Timestamp] - ERROR - User input error: Entrance score must be between 0 and 100.`

---

## 2. Student Management System (`student_system.py`)

*   **Exceptions Caught:**
    *   `ValueError`: Raised when users provide empty names or subjects, non-alphabetic names, non-numeric grades, or grades outside the 0–100 range. Also applied to validate correct menu choices (1-6).
    *   `Exception`: Catches unexpected runtime crashes.
*   **Recovery Action:** Handled inside the main menu's `while True` loop. Execution skips the menu action and loops back to prompt for the user's choice, preventing the application from crashing and losing unsaved data in `records`. Valid operations are executed in the `else` block to separate happy-path logic from risky input-parsing block. The `finally` block denotes the completion of the operation.
*   **What the User Sees:** Clean, specific feedback such as `[Error] Invalid Input: Marks must be between 0 and 100, got 150. Please try again.`
*   **What Gets Logged Internally:** No internal logging is configured for this specific program (per the requirement of logging in "at least one program").

---

## 3. Password Strength Analyzer & Generator (`password_tool.py`)

*   **Exceptions Caught:**
    *   `ValueError`: Raised when an empty string is provided to the analyzer, or when the user inputs an invalid, blank, or improperly sized length (e.g., < 8 or > 128) to the generator.
    *   `Exception`: Fallback exception handler.
*   **Recovery Action:** Both the analyzer block and the generator block use continuous `while True` loops. Empty inputs or invalid length integers trigger the `except` block, print an error, and repeat the loop. Generating and validating passwords happen in `else` blocks avoiding extra logic in the `try` block. A `finally` block executes `>> --- Analysis/Generation attempt finished ---` to denote the end of the input cycle.
*   **What the User Sees:** User-friendly messages indicating the issue, such as `>> [Error] Password length should be at least 8 for good security, got 4.`
*   **What Gets Logged Internally:** None. (Handled in program 1).
