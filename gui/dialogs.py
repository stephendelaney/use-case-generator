"""
Dialog utilities for the GUI.
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import logging

logger = logging.getLogger(__name__)


def show_error(parent, title, message):
    """Show an error dialog."""
    messagebox.showerror(title, message, parent=parent)
    logger.error(f"{title}: {message}")


def show_info(parent, title, message):
    """Show an info dialog."""
    messagebox.showinfo(title, message, parent=parent)
    logger.info(f"{title}: {message}")


def show_warning(parent, title, message):
    """Show a warning dialog."""
    messagebox.showwarning(title, message, parent=parent)
    logger.warning(f"{title}: {message}")


def ask_yes_no(parent, title, message):
    """Ask a yes/no question."""
    return messagebox.askyesno(title, message, parent=parent)


def open_file_dialog(parent, title="Open File", filetypes=None):
    """
    Show file open dialog.
    
    Args:
        parent: Parent window
        title: Dialog title
        filetypes: List of (description, pattern) tuples
        
    Returns:
        str: Selected file path or empty string
    """
    if filetypes is None:
        filetypes = [("BPMN files", "*.bpmn"), ("All files", "*.*")]
    
    return filedialog.askopenfilename(
        parent=parent,
        title=title,
        filetypes=filetypes
    )


def save_file_dialog(parent, title="Save File", filetypes=None, default_extension=None):
    """
    Show file save dialog.
    
    Args:
        parent: Parent window
        title: Dialog title
        filetypes: List of (description, pattern) tuples
        default_extension: Default file extension
        
    Returns:
        str: Selected file path or empty string
    """
    if filetypes is None:
        filetypes = [("All files", "*.*")]
    
    return filedialog.asksaveasfilename(
        parent=parent,
        title=title,
        filetypes=filetypes,
        defaultextension=default_extension
    )


def show_about_dialog(parent):
    """Show About dialog."""
    from config import APP_NAME, APP_VERSION, APP_AUTHOR
    
    message = f"""{APP_NAME}
Version {APP_VERSION}

A tool to transform BPMN diagrams into Use Case diagrams and descriptions.

Based on the research paper:
"From Business Process Models to Use Case Models"
by Estrela Cruz et al.

{APP_AUTHOR}
"""
    
    messagebox.showinfo("About", message, parent=parent)
