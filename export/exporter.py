"""
Export functionality for use case models and diagrams.
"""

import json
import logging
from typing import Optional
from use_case_generator.models import UseCaseModel
from diagram_generator.plantuml_generator import PlantUMLGenerator

logger = logging.getLogger(__name__)


class Exporter:
    """Handles exporting use case models and diagrams in various formats."""
    
    def __init__(self, model: UseCaseModel, plantuml_generator: Optional[PlantUMLGenerator] = None):
        """
        Initialize exporter.
        
        Args:
            model: Use case model to export
            plantuml_generator: Optional PlantUML generator instance
        """
        self.model = model
        self.plantuml_generator = plantuml_generator
    
    def export_text(self, filepath: str) -> bool:
        """
        Export use case descriptions as plain text.
        
        Args:
            filepath: Output file path
            
        Returns:
            bool: True if successful
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(self.model.to_text())
            logger.info(f"Exported text to: {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error exporting text: {e}")
            return False
    
    def export_markdown(self, filepath: str) -> bool:
        """
        Export use case descriptions as Markdown.
        
        Args:
            filepath: Output file path
            
        Returns:
            bool: True if successful
        """
        try:
            lines = []
            lines.append(f"# Use Case Model: {self.model.name}\n")
            
            # List of actors
            if self.model.actors:
                lines.append("## Actors\n")
                for actor in sorted(self.model.actors, key=lambda a: a.name):
                    lines.append(f"- {actor.name}")
                lines.append("")
            
            # Use cases
            lines.append("## Use Cases\n")
            for i, uc in enumerate(self.model.use_cases, 1):
                lines.append(f"### {i}. {uc.name}\n")
                lines.append("| Field | Value |")
                lines.append("|-------|-------|")
                
                if uc.actors:
                    actor_names = ", ".join([a.name for a in uc.actors])
                    lines.append(f"| **Actors** | {actor_names} |")
                
                if uc.trigger:
                    lines.append(f"| **Trigger** | {uc.trigger} |")
                
                if uc.pre_conditions:
                    pre_cond = " AND ".join(uc.pre_conditions)
                    lines.append(f"| **Pre-condition** | {pre_cond} |")
                
                if uc.scenario:
                    scenario_text = "<br>".join([f"{j}. {step}" for j, step in enumerate(uc.scenario, 1)])
                    lines.append(f"| **Scenario** | {scenario_text} |")
                
                if uc.post_conditions:
                    post_cond = " AND ".join(uc.post_conditions)
                    lines.append(f"| **Post-condition** | {post_cond} |")
                
                lines.append("")
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("\n".join(lines))
            
            logger.info(f"Exported markdown to: {filepath}")
            return True
        
        except Exception as e:
            logger.error(f"Error exporting markdown: {e}")
            return False
    
    def export_json(self, filepath: str) -> bool:
        """
        Export use case model as JSON.
        
        Args:
            filepath: Output file path
            
        Returns:
            bool: True if successful
        """
        try:
            data = {
                "model_name": self.model.name,
                "actors": [
                    {"id": actor.id, "name": actor.name}
                    for actor in sorted(self.model.actors, key=lambda a: a.name)
                ],
                "use_cases": [
                    {
                        "id": uc.id,
                        "name": uc.name,
                        "actors": [{"id": a.id, "name": a.name} for a in uc.actors],
                        "trigger": uc.trigger,
                        "pre_conditions": uc.pre_conditions,
                        "scenario": uc.scenario,
                        "post_conditions": uc.post_conditions
                    }
                    for uc in self.model.use_cases
                ]
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Exported JSON to: {filepath}")
            return True
        
        except Exception as e:
            logger.error(f"Error exporting JSON: {e}")
            return False
    
    def export_html(self, filepath: str, diagram_path: Optional[str] = None) -> bool:
        """
        Export use case model as HTML report.
        
        Args:
            filepath: Output file path
            diagram_path: Optional path to diagram image to embed
            
        Returns:
            bool: True if successful
        """
        try:
            html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Use Case Model: {self.model.name}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 1000px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #4CAF50;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #555;
            margin-top: 30px;
        }}
        .use-case {{
            background-color: white;
            border-left: 4px solid #4CAF50;
            padding: 20px;
            margin: 20px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .use-case h3 {{
            margin-top: 0;
            color: #4CAF50;
        }}
        .field {{
            margin: 10px 0;
        }}
        .field-label {{
            font-weight: bold;
            color: #666;
        }}
        .actors {{
            background-color: #e8f5e9;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        .scenario-step {{
            padding: 5px 0;
            padding-left: 20px;
        }}
        img {{
            max-width: 100%;
            height: auto;
            margin: 20px 0;
        }}
    </style>
</head>
<body>
    <h1>Use Case Model: {self.model.name}</h1>
"""
            
            # Add diagram if provided
            if diagram_path:
                html += f'    <div class="diagram">\n'
                html += f'        <h2>Use Case Diagram</h2>\n'
                html += f'        <img src="{diagram_path}" alt="Use Case Diagram">\n'
                html += f'    </div>\n'
            
            # Add actors
            if self.model.actors:
                html += '    <div class="actors">\n'
                html += '        <h2>Actors</h2>\n'
                html += '        <ul>\n'
                for actor in sorted(self.model.actors, key=lambda a: a.name):
                    html += f'            <li>{actor.name}</li>\n'
                html += '        </ul>\n'
                html += '    </div>\n'
            
            # Add use cases
            html += '    <h2>Use Cases</h2>\n'
            for i, uc in enumerate(self.model.use_cases, 1):
                html += f'    <div class="use-case">\n'
                html += f'        <h3>{i}. {uc.name}</h3>\n'
                
                if uc.actors:
                    actor_names = ", ".join([a.name for a in uc.actors])
                    html += f'        <div class="field">\n'
                    html += f'            <span class="field-label">Actors:</span> {actor_names}\n'
                    html += f'        </div>\n'
                
                if uc.trigger:
                    html += f'        <div class="field">\n'
                    html += f'            <span class="field-label">Trigger:</span> {uc.trigger}\n'
                    html += f'        </div>\n'
                
                if uc.pre_conditions:
                    html += f'        <div class="field">\n'
                    html += f'            <span class="field-label">Pre-condition:</span> {" AND ".join(uc.pre_conditions)}\n'
                    html += f'        </div>\n'
                
                if uc.scenario:
                    html += f'        <div class="field">\n'
                    html += f'            <span class="field-label">Scenario:</span>\n'
                    html += f'            <div class="scenario-steps">\n'
                    for step in uc.scenario:
                        html += f'                <div class="scenario-step">• {step}</div>\n'
                    html += f'            </div>\n'
                    html += f'        </div>\n'
                
                if uc.post_conditions:
                    html += f'        <div class="field">\n'
                    html += f'            <span class="field-label">Post-condition:</span> {" AND ".join(uc.post_conditions)}\n'
                    html += f'        </div>\n'
                
                html += '    </div>\n'
            
            html += """</body>
</html>"""
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html)
            
            logger.info(f"Exported HTML to: {filepath}")
            return True
        
        except Exception as e:
            logger.error(f"Error exporting HTML: {e}")
            return False
    
    def export_diagram_png(self, filepath: str) -> bool:
        """Export use case diagram as PNG."""
        if not self.plantuml_generator:
            logger.error("No PlantUML generator available")
            return False
        
        return self.plantuml_generator.render_to_file(filepath, 'png')
    
    def export_diagram_svg(self, filepath: str) -> bool:
        """Export use case diagram as SVG."""
        if not self.plantuml_generator:
            logger.error("No PlantUML generator available")
            return False
        
        return self.plantuml_generator.render_to_file(filepath, 'svg')
    
    def export_plantuml_source(self, filepath: str) -> bool:
        """Export PlantUML source code."""
        if not self.plantuml_generator:
            logger.error("No PlantUML generator available")
            return False
        
        try:
            self.plantuml_generator.save_plantuml_source(filepath)
            return True
        except Exception as e:
            logger.error(f"Error exporting PlantUML source: {e}")
            return False
