"""
Utility functions for the BPMN to Use Case Generator application.
"""

import os
import logging
from config import LOG_LEVEL, LOG_FORMAT


def setup_logging():
    """Configure application logging."""
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format=LOG_FORMAT
    )
    return logging.getLogger(__name__)


def validate_bpmn_file(filepath):
    """
    Validate that a file exists and has .bpmn extension.
    
    Args:
        filepath: Path to the BPMN file
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not os.path.exists(filepath):
        return False, f"File does not exist: {filepath}"
    
    if not filepath.lower().endswith('.bpmn'):
        return False, "File must have .bpmn extension"
    
    if os.path.getsize(filepath) == 0:
        return False, "File is empty"
    
    return True, ""


def sanitize_filename(filename):
    """
    Remove invalid characters from filename.
    
    Args:
        filename: Original filename
        
    Returns:
        str: Sanitized filename
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename


def format_use_case_name(activity_name):
    """
    Format activity name as use case name.
    
    Args:
        activity_name: BPMN activity name
        
    Returns:
        str: Formatted use case name
    """
    if not activity_name:
        return "Unnamed Use Case"
    
    # Capitalize first letter if not already
    return activity_name[0].upper() + activity_name[1:] if activity_name else ""


def format_actor_name(participant_name):
    """
    Format participant name as actor name.
    
    Args:
        participant_name: BPMN participant name
        
    Returns:
        str: Formatted actor name
    """
    if not participant_name:
        return "Unknown Actor"
    
    return participant_name.strip()


def ensure_dir_exists(directory):
    """
    Create directory if it doesn't exist.
    
    Args:
        directory: Path to directory
    """
    if not os.path.exists(directory):
        os.makedirs(directory)
