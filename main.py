"""
BPMN to Use Case Generator - Main Application
Transforms BPMN diagrams into Use Case diagrams and descriptions.
"""

import tkinter as tk
from tkinter import ttk
import sys

from gui.main_window import MainWindow
from utils import setup_logging
from config import OUTPUT_DIR
from utils import ensure_dir_exists

def main():
    """Main application entry point."""
    # Setup logging
    setup_logging()
    
    # Ensure output directory exists
    ensure_dir_exists(OUTPUT_DIR)
    
    # Create main window
    root = tk.Tk()
    
    # Set theme
    style = ttk.Style()
    if sys.platform == 'darwin':  # macOS
        style.theme_use('aqua')
    elif sys.platform == 'win32':  # Windows
        style.theme_use('vista')
    else:  # Linux
        style.theme_use('clam')
    
    # Create and run application
    app = MainWindow(root)
    root.mainloop()


if __name__ == '__main__':
    main()
