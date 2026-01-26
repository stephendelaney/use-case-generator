"""
Configuration settings for the BPMN to Use Case Generator application.
"""

import os

# Application metadata
APP_NAME = "BPMN to Use Case Generator"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Auto-generated from Research Paper Rules"

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXAMPLES_DIR = os.path.join(BASE_DIR, "examples")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# PlantUML configuration
PLANTUML_JAR_PATH = os.path.join(BASE_DIR, "plantuml.jar")
PLANTUML_SERVER_URL = "http://www.plantuml.com/plantuml/png/"
USE_PLANTUML_SERVER = True  # Set to False to use local JAR

# BPMN 2.0 namespace
BPMN_NAMESPACE = {
    'bpmn': 'http://www.omg.org/spec/BPMN/20100524/MODEL',
    'bpmndi': 'http://www.omg.org/spec/BPMN/20100524/DI',
    'dc': 'http://www.omg.org/spec/DD/20100524/DC',
    'di': 'http://www.omg.org/spec/DD/20100524/DI',
}

# UI Configuration
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
WINDOW_MIN_WIDTH = 800
WINDOW_MIN_HEIGHT = 600

# Export formats
SUPPORTED_EXPORT_FORMATS = {
    'text': 'Plain Text (*.txt)',
    'markdown': 'Markdown (*.md)',
    'json': 'JSON (*.json)',
    'html': 'HTML Report (*.html)',
    'png': 'PNG Image (*.png)',
    'svg': 'SVG Image (*.svg)',
    'plantuml': 'PlantUML Source (*.puml)',
}

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
