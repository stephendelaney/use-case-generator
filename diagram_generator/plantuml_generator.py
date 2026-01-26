"""
PlantUML diagram generator.
Generates PlantUML syntax and renders use case diagrams.
"""

import logging
import os
import subprocess
import zlib
import urllib.request
import urllib.error
from typing import Optional
from use_case_generator.models import UseCaseModel, UseCase, Actor
from config import USE_PLANTUML_SERVER, PLANTUML_JAR_PATH, PLANTUML_SERVER_URL

logger = logging.getLogger(__name__)


class PlantUMLGenerator:
    """Generates PlantUML diagrams from Use Case models."""
    
    def __init__(self):
        self.plantuml_code = ""
    
    def generate_plantuml(self, model: UseCaseModel) -> str:
        """
        Generate PlantUML syntax from use case model.
        
        Args:
            model: Use case model
            
        Returns:
            str: PlantUML source code
        """
        logger.info(f"Generating PlantUML diagram for: {model.name}")
        
        lines = []
        lines.append("@startuml")
        lines.append("left to right direction")
        lines.append(f"'Use Case Diagram: {model.name}")
        lines.append("")
        
        # Define actors
        actor_map = {}
        for i, actor in enumerate(sorted(model.actors, key=lambda a: a.name), 1):
            actor_id = f"actor{i}"
            actor_map[actor.id] = actor_id
            # Escape special characters in actor names
            safe_name = actor.name.replace('"', '\\"')
            lines.append(f'actor "{safe_name}" as {actor_id}')
        
        lines.append("")
        
        # Define use cases in a rectangle
        lines.append(f'rectangle "{model.name}" {{')
        
        uc_map = {}
        for i, use_case in enumerate(model.use_cases, 1):
            uc_id = f"UC{i}"
            uc_map[use_case.id] = uc_id
            # Escape special characters in use case names
            safe_name = use_case.name.replace('"', '\\"')
            lines.append(f'  usecase "{safe_name}" as {uc_id}')
        
        lines.append("}")
        lines.append("")
        
        # Define associations between actors and use cases
        for use_case in model.use_cases:
            uc_id = uc_map.get(use_case.id)
            if not uc_id:
                continue
            
            for actor in use_case.actors:
                actor_id = actor_map.get(actor.id)
                if actor_id:
                    lines.append(f"{actor_id} --> {uc_id}")
        
        lines.append("")
        lines.append("@enduml")
        
        self.plantuml_code = "\n".join(lines)
        logger.debug(f"Generated PlantUML code:\n{self.plantuml_code}")
        
        return self.plantuml_code
    
    def save_plantuml_source(self, filepath: str):
        """
        Save PlantUML source code to file.
        
        Args:
            filepath: Output file path
        """
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(self.plantuml_code)
        logger.info(f"Saved PlantUML source to: {filepath}")
    
    def render_to_file(self, output_path: str, format: str = 'png') -> bool:
        """
        Render PlantUML diagram to image file.
        
        Args:
            output_path: Output file path
            format: Output format ('png' or 'svg')
            
        Returns:
            bool: True if successful
        """
        if not self.plantuml_code:
            logger.error("No PlantUML code to render")
            return False
        
        if USE_PLANTUML_SERVER:
            return self._render_via_server(output_path, format)
        else:
            return self._render_via_jar(output_path, format)
    
    def _render_via_jar(self, output_path: str, format: str) -> bool:
        """Render using local PlantUML JAR file."""
        if not os.path.exists(PLANTUML_JAR_PATH):
            logger.error(f"PlantUML JAR not found at: {PLANTUML_JAR_PATH}")
            logger.info("Please download plantuml.jar or use server mode")
            return False
        
        try:
            # Create temporary file with PlantUML code
            temp_puml = output_path.rsplit('.', 1)[0] + '.puml'
            self.save_plantuml_source(temp_puml)
            
            # Run PlantUML
            format_arg = f'-t{format}'
            cmd = ['java', '-jar', PLANTUML_JAR_PATH, format_arg, temp_puml]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Rendered diagram to: {output_path}")
                return True
            else:
                logger.error(f"PlantUML error: {result.stderr}")
                return False
        
        except Exception as e:
            logger.error(f"Error rendering via JAR: {e}")
            return False
    
    def _render_via_server(self, output_path: str, format: str) -> bool:
        """Render using PlantUML web service."""
        try:
            # Encode PlantUML code for URL
            encoded = self._encode_plantuml(self.plantuml_code)
            
            # Build URL
            if format == 'svg':
                url = f"http://www.plantuml.com/plantuml/svg/{encoded}"
            else:
                url = f"http://www.plantuml.com/plantuml/png/{encoded}"
            
            logger.debug(f"Fetching diagram from: {url}")
            
            # Fetch diagram
            with urllib.request.urlopen(url, timeout=30) as response:
                content = response.read()
                
            # Save to file
            with open(output_path, 'wb') as f:
                f.write(content)
            
            logger.info(f"Rendered diagram to: {output_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error rendering via server: {e}")
            return False
    
    def _encode_plantuml(self, source: str) -> str:
        """
        Encode PlantUML source for URL.
        Uses PlantUML's specific encoding scheme.
        """
        # PlantUML uses a custom base64-like alphabet
        plantuml_alphabet = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_'
        
        # Compress using deflate
        compressed = zlib.compress(source.encode('utf-8'))[2:-4]  # Remove zlib header and checksum
        
        # Encode using PlantUML's custom encoding (every 3 bytes -> 4 characters)
        result = []
        for i in range(0, len(compressed), 3):
            # Get up to 3 bytes
            b1 = compressed[i] if i < len(compressed) else 0
            b2 = compressed[i+1] if i+1 < len(compressed) else 0
            b3 = compressed[i+2] if i+2 < len(compressed) else 0
            
            # Convert to 4 characters using PlantUML alphabet
            result.append(plantuml_alphabet[b1 >> 2])
            result.append(plantuml_alphabet[((b1 & 0x3) << 4) | (b2 >> 4)])
            result.append(plantuml_alphabet[((b2 & 0xF) << 2) | (b3 >> 6)])
            result.append(plantuml_alphabet[b3 & 0x3F])
        
        return ''.join(result)
    
    def get_plantuml_code(self) -> str:
        """Get the generated PlantUML source code."""
        return self.plantuml_code
