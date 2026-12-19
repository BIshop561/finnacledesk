"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message (case-insensitive E followed by 3 digits)
    pattern = r'[Ee]\d{3}'
    found_ids = re.findall(pattern, text)
    
    # Convert asker_id to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is not the asker's own
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            return {
                "title": "I can only show you your own claims",
                "reason": "You asked about another employee's data, but I can only show you your own information."
            }
    
    # No non-matching IDs found
    return None

