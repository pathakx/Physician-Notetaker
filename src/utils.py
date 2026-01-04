"""
Utility functions for text processing and formatting
"""

import re
import json
from typing import List, Dict, Tuple


def preprocess_text(text: str) -> str:
    """
    Clean and normalize text for processing
    
    Args:
        text: Raw text input
        
    Returns:
        Cleaned text
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove leading/trailing whitespace
    text = text.strip()
    return text


def segment_by_speaker(transcript: str) -> List[Dict[str, str]]:
    """
    Segment transcript by speaker (Physician vs Patient)
    
    Args:
        transcript: Full conversation transcript
        
    Returns:
        List of segments with speaker and text
    """
    segments = []
    lines = transcript.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Match "Speaker: Text" pattern
        match = re.match(r'^(Physician|Patient|Doctor):\s*(.+)$', line, re.IGNORECASE)
        if match:
            speaker = match.group(1).lower()
            # Normalize "Doctor" to "Physician"
            if speaker == 'doctor':
                speaker = 'physician'
            text = match.group(2).strip()
            
            segments.append({
                'speaker': speaker,
                'text': text
            })
        elif line.startswith('[') and line.endswith(']'):
            # Physical examination or other notes
            segments.append({
                'speaker': 'note',
                'text': line[1:-1]  # Remove brackets
            })
    
    return segments


def get_patient_statements(segments: List[Dict[str, str]]) -> List[str]:
    """
    Extract all patient statements
    
    Args:
        segments: List of conversation segments
        
    Returns:
        List of patient statements
    """
    return [seg['text'] for seg in segments if seg['speaker'] == 'patient']


def get_physician_statements(segments: List[Dict[str, str]]) -> List[str]:
    """
    Extract all physician statements
    
    Args:
        segments: List of conversation segments
        
    Returns:
        List of physician statements
    """
    return [seg['text'] for seg in segments if seg['speaker'] == 'physician']


def get_notes(segments: List[Dict[str, str]]) -> List[str]:
    """
    Extract all notes (e.g., physical examination)
    
    Args:
        segments: List of conversation segments
        
    Returns:
        List of notes
    """
    return [seg['text'] for seg in segments if seg['speaker'] == 'note']


def format_json_output(data: Dict, indent: int = 2) -> str:
    """
    Format dictionary as pretty JSON
    
    Args:
        data: Dictionary to format
        indent: Indentation spaces
        
    Returns:
        Formatted JSON string
    """
    return json.dumps(data, indent=indent, ensure_ascii=False)


def save_json(data: Dict, filepath: str) -> None:
    """
    Save dictionary as JSON file
    
    Args:
        data: Dictionary to save
        filepath: Output file path
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_transcript(filepath: str) -> str:
    """
    Load transcript from file
    
    Args:
        filepath: Path to transcript file
        
    Returns:
        Transcript text
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()
