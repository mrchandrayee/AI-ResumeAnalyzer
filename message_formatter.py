import re

def clean_interview_message(message):
    """Clean up interview message by removing repetitions and fixing formatting"""
    
    # Remove duplicate sentences
    sentences = message.split('.')
    unique_sentences = []
    seen = set()
    
    for sentence in sentences:
        sentence = sentence.strip()
        if sentence and sentence not in seen and len(sentence) > 10:
            unique_sentences.append(sentence)
            seen.add(sentence)
    
    # Rejoin sentences
    cleaned_message = '. '.join(unique_sentences)
    
    # Fix common truncation issues
    cleaned_message = re.sub(r'\bpeScript\b', 'TypeScript', cleaned_message)
    cleaned_message = re.sub(r'\bJavaScript\b', 'JavaScript', cleaned_message)
    
    # Ensure proper ending
    if not cleaned_message.endswith('.'):
        cleaned_message += '.'
    
    return cleaned_message

def validate_message_quality(message):
    """Validate message quality and return issues found"""
    issues = []
    
    # Check for repetition
    sentences = message.split('.')
    if len(sentences) != len(set(sentences)):
        issues.append("Contains duplicate sentences")
    
    # Check for truncated words
    truncated_words = re.findall(r'\b[a-z]*Script\b', message)
    if any(word.startswith('pe') or word.startswith('Ja') for word in truncated_words):
        issues.append("Contains truncated technical terms")
    
    # Check minimum length
    if len(message) < 200:
        issues.append("Message too short")
    
    return issues
