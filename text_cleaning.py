import re

def clean_text(text: str) -> str:

    text = text.lower()
    # Remove email addresses
    text = re.sub(r'\b[\w\.-]+@[\w\.-]+\.\w+\b', '', text)
    # Remove phone numbers (simple patterns, e.g., 0123456789, +880123456789, (012) 345-6789)
    text = re.sub(r'(\+?\d{1,3}[-.\s]?)?(\(?\d{3,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{3,4}', '', text)
    # Remove quoted names with emails, e.g., "Name" <email@domain>
    text = re.sub(r'"[^"]*"\s*<[\w\.-]+@[\w\.-]+\.\w+>', '', text)
    # Remove extra whitespace before/after removing special chars
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters and digits
    text = re.sub(r'[^a-z\s]', '', text)
    # Remove extra whitespace again
    text = re.sub(r'\s+', ' ', text)
    return text.strip()
