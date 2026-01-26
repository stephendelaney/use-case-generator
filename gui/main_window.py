"""
Main application window.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import logging
import os
from typing import Optional

from config import (
    APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT,
    WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT, OUTPUT_DIR
)
from utils import validate_bpmn_file, ensure_dir_exists, setup_logging
from bpmn_parser import BPMNParser, BPMNProcess
from use_case_generator import UseCaseGenerator, UseCaseModel
from diagram_generator import PlantUMLGenerator
from export import Exporter
from gui import dialogs

logger = logging.getLogger(__name__)


class MainWindow:
    """Main application window."""
    
    def __init__(self, root):
        """
        Initialize main window.
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        
        # Data
        self.current_file = ""
        self.bpmn_process: Optional[BPMNProcess] = None
        self.use_case_model: Optional[UseCaseModel] = None
        self.plantuml_generator: Optional[PlantUMLGenerator] = None
        
        # Setup UI
        self._create_menu()
        self._create_toolbar()
        self._create_main_layout()
        self._create_statusbar()
        
        logger.info("Main window initialized")
    
    def _create_menu(self):
        """Create menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open BPMN File...", command=self.open_file, accelerator="Cmd+O")
        file_menu.add_separator()
        file_menu.add_command(label="Export Text...", command=lambda: self.export('text'))
        file_menu.add_command(label="Export Markdown...", command=lambda: self.export('markdown'))
        file_menu.add_command(label="Export JSON...", command=lambda: self.export('json'))
        file_menu.add_command(label="Export HTML...", command=lambda: self.export('html'))
        file_menu.add_separator()
        file_menu.add_command(label="Export Diagram PNG...", command=lambda: self.export('png'))
        file_menu.add_command(label="Export Diagram SVG...", command=lambda: self.export('svg'))
        file_menu.add_command(label="Export PlantUML...", command=lambda: self.export('plantuml'))
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=lambda: dialogs.show_about_dialog(self.root))
    
    def _create_toolbar(self):
        """Create toolbar."""
        toolbar = ttk.Frame(self.root, relief=tk.RAISED, borderwidth=1)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        # Open button
        open_btn = ttk.Button(toolbar, text="📂 Open BPMN", command=self.open_file)
        open_btn.pack(side=tk.LEFT, padx=2)
        
        # Generate button
        self.generate_btn = ttk.Button(
            toolbar, text="🔄 Generate Use Cases",
            command=self.generate_use_cases, state=tk.DISABLED
        )
        self.generate_btn.pack(side=tk.LEFT, padx=2)
        
        # Export button
        self.export_btn = ttk.Button(
            toolbar, text="💾 Export",
            command=lambda: self.export('text'), state=tk.DISABLED
        )
        self.export_btn.pack(side=tk.LEFT, padx=2)
    
    def _create_main_layout(self):
        """Create main layout with split panes."""
        # Main paned window (horizontal split)
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel: BPMN elements tree
        left_frame = ttk.LabelFrame(main_paned, text="BPMN Elements", padding=10)
        main_paned.add(left_frame, weight=1)
        
        # Tree view for BPMN elements
        tree_scroll = ttk.Scrollbar(left_frame)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.bpmn_tree = ttk.Treeview(
            left_frame, yscrollcommand=tree_scroll.set,
            selectmode='browse'
        )
        self.bpmn_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.config(command=self.bpmn_tree.yview)
        
        self.bpmn_tree.heading('#0', text='BPMN Structure')
        
        # Right panel: Use case output
        right_frame = ttk.LabelFrame(main_paned, text="Generated Use Cases", padding=10)
        main_paned.add(right_frame, weight=2)
        
        # Text area for use case descriptions
        self.output_text = scrolledtext.ScrolledText(
            right_frame, wrap=tk.WORD, width=60, height=30,
            font=('Courier', 10)
        )
        self.output_text.pack(fill=tk.BOTH, expand=True)
    
    def _create_statusbar(self):
        """Create status bar."""
        self.statusbar = ttk.Label(
            self.root, text="Ready", relief=tk.SUNKEN, anchor=tk.W
        )
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def set_status(self, message):
        """Update status bar message."""
        self.statusbar.config(text=message)
        self.root.update_idletasks()
    
    def open_file(self):
        """Open a BPMN file."""
        filepath = dialogs.open_file_dialog(
            self.root,
            title="Open BPMN File",
            filetypes=[("BPMN files", "*.bpmn"), ("XML files", "*.xml"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        # Validate file
        is_valid, error_msg = validate_bpmn_file(filepath)
        if not is_valid:
            dialogs.show_error(self.root, "Invalid File", error_msg)
            return
        
        self.current_file = filepath
        self.set_status(f"Loading: {os.path.basename(filepath)}")
        
        try:
            # Parse BPMN file
            parser = BPMNParser()
            self.bpmn_process = parser.parse_file(filepath)
            
            # Update UI
            self._populate_bpmn_tree()
            self.generate_btn.config(state=tk.NORMAL)
            
            self.set_status(f"Loaded: {os.path.basename(filepath)}")
            logger.info(f"Loaded BPMN file: {filepath}")
            
            # Auto-generate use cases
            self.generate_use_cases()
        
        except Exception as e:
            error_msg = f"Error parsing BPMN file: {str(e)}"
            dialogs.show_error(self.root, "Parse Error", error_msg)
            self.set_status("Error loading file")
            logger.error(error_msg, exc_info=True)
    
    def _populate_bpmn_tree(self):
        """Populate tree view with BPMN elements."""
        # Clear existing items
        for item in self.bpmn_tree.get_children():
            self.bpmn_tree.delete(item)
        
        if not self.bpmn_process:
            return
        
        # Add process
        process_node = self.bpmn_tree.insert(
            '', 'end', text=f"Process: {self.bpmn_process.name}", open=True
        )
        
        # Add participants
        if self.bpmn_process.participants:
            participants_node = self.bpmn_tree.insert(
                process_node, 'end', text=f"Participants ({len(self.bpmn_process.participants)})", open=True
            )
            for p in self.bpmn_process.participants:
                self.bpmn_tree.insert(participants_node, 'end', text=p.name or p.id)
        
        # Add activities
        if self.bpmn_process.activities:
            activities_node = self.bpmn_tree.insert(
                process_node, 'end', text=f"Activities ({len(self.bpmn_process.activities)})", open=True
            )
            for a in self.bpmn_process.activities:
                self.bpmn_tree.insert(activities_node, 'end', text=a.name or a.id)
        
        # Add gateways
        if self.bpmn_process.gateways:
            gateways_node = self.bpmn_tree.insert(
                process_node, 'end', text=f"Gateways ({len(self.bpmn_process.gateways)})", open=False
            )
            for g in self.bpmn_process.gateways:
                self.bpmn_tree.insert(
                    gateways_node, 'end', 
                    text=f"{g.gateway_type.value}: {g.name or g.id}"
                )
        
        # Add events
        if self.bpmn_process.events:
            events_node = self.bpmn_tree.insert(
                process_node, 'end', text=f"Events ({len(self.bpmn_process.events)})", open=False
            )
            for e in self.bpmn_process.events:
                self.bpmn_tree.insert(
                    events_node, 'end', 
                    text=f"{e.event_type.value}: {e.name or e.id}"
                )
        
        # Add flows
        flow_count = len(self.bpmn_process.sequence_flows) + len(self.bpmn_process.message_flows)
        if flow_count > 0:
            flows_node = self.bpmn_tree.insert(
                process_node, 'end', text=f"Flows ({flow_count})", open=False
            )
    
    def generate_use_cases(self):
        """Generate use cases from the BPMN process."""
        if not self.bpmn_process:
            return
        
        self.set_status("Generating use cases...")
        
        try:
            # Generate use case model
            generator = UseCaseGenerator()
            self.use_case_model = generator.generate(self.bpmn_process)
            
            # Generate PlantUML diagram
            self.plantuml_generator = PlantUMLGenerator()
            self.plantuml_generator.generate_plantuml(self.use_case_model)
            
            # Display use cases
            self._display_use_cases()
            
            # Enable export
            self.export_btn.config(state=tk.NORMAL)
            
            self.set_status(f"Generated {len(self.use_case_model.use_cases)} use cases")
            logger.info("Use cases generated successfully")
        
        except Exception as e:
            error_msg = f"Error generating use cases: {str(e)}"
            dialogs.show_error(self.root, "Generation Error", error_msg)
            self.set_status("Error generating use cases")
            logger.error(error_msg, exc_info=True)
    
    def _display_use_cases(self):
        """Display use cases in the text area."""
        if not self.use_case_model:
            return
        
        # Clear existing text
        self.output_text.delete('1.0', tk.END)
        
        # Insert use case text
        text = self.use_case_model.to_text()
        self.output_text.insert('1.0', text)
        
        # Also insert PlantUML code
        if self.plantuml_generator:
            self.output_text.insert(tk.END, "\n\n" + "="*50 + "\n")
            self.output_text.insert(tk.END, "PlantUML Diagram Code:\n")
            self.output_text.insert(tk.END, "="*50 + "\n\n")
            self.output_text.insert(tk.END, self.plantuml_generator.get_plantuml_code())
    
    def export(self, format_type):
        """
        Export use case model in specified format.
        
        Args:
            format_type: Export format ('text', 'markdown', 'json', 'html', 'png', 'svg', 'plantuml')
        """
        if not self.use_case_model:
            dialogs.show_warning(
                self.root, "No Data", 
                "Please load a BPMN file and generate use cases first."
            )
            return
        
        # Ensure output directory exists
        ensure_dir_exists(OUTPUT_DIR)
        
        # Define file types and extensions
        format_config = {
            'text': ([("Text files", "*.txt")], '.txt'),
            'markdown': ([("Markdown files", "*.md")], '.md'),
            'json': ([("JSON files", "*.json")], '.json'),
            'html': ([("HTML files", "*.html")], '.html'),
            'png': ([("PNG images", "*.png")], '.png'),
            'svg': ([("SVG images", "*.svg")], '.svg'),
            'plantuml': ([("PlantUML files", "*.puml")], '.puml'),
        }
        
        filetypes, extension = format_config.get(format_type, ([("All files", "*.*")], ''))
        
        # Show save dialog
        filepath = dialogs.save_file_dialog(
            self.root,
            title=f"Export as {format_type.upper()}",
            filetypes=filetypes,
            default_extension=extension
        )
        
        if not filepath:
            return
        
        self.set_status(f"Exporting to {format_type}...")
        
        try:
            # Create exporter
            exporter = Exporter(self.use_case_model, self.plantuml_generator)
            
            # Export based on format
            success = False
            if format_type == 'text':
                success = exporter.export_text(filepath)
            elif format_type == 'markdown':
                success = exporter.export_markdown(filepath)
            elif format_type == 'json':
                success = exporter.export_json(filepath)
            elif format_type == 'html':
                success = exporter.export_html(filepath)
            elif format_type == 'png':
                success = exporter.export_diagram_png(filepath)
            elif format_type == 'svg':
                success = exporter.export_diagram_svg(filepath)
            elif format_type == 'plantuml':
                success = exporter.export_plantuml_source(filepath)
            
            if success:
                dialogs.show_info(
                    self.root, "Export Successful",
                    f"Exported to: {filepath}"
                )
                self.set_status(f"Exported to {format_type}")
            else:
                dialogs.show_error(
                    self.root, "Export Failed",
                    f"Failed to export to {format_type}"
                )
                self.set_status("Export failed")
        
        except Exception as e:
            error_msg = f"Error exporting: {str(e)}"
            dialogs.show_error(self.root, "Export Error", error_msg)
            self.set_status("Export error")
            logger.error(error_msg, exc_info=True)
