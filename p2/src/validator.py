import re

def validate_c_star_assertion(text: str) -> bool:
    """
    Validates that the string is exactly one C* assert() statement.
    """
    if not text:
        return False
    
    text = text.strip()
    # Matches: assert(any_content);
    pattern = r"^assert\(.+\);$"
    
    if not re.match(pattern, text):
        return False
    
    # Simple check for balanced parentheses
    if text.count('(') != text.count(')'):
        return False
        
    return True

def extract_assertion(raw_response: str) -> str:
    """
    Finds the first line in the LLM response that looks like an assertion.
    """
    lines = raw_response.strip().split('\n')
    for line in lines:
        clean = line.strip()
        # Look for the line that starts with 'assert' and ends with ';'
        if clean.lower().startswith("assert") and clean.endswith(";"):
            if validate_c_star_assertion(clean):
                return clean
    return ""
