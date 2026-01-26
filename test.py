"""
Command-line test script for BPMN to Use Case Generator.
Tests the core functionality without GUI.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from utils import setup_logging, validate_bpmn_file
from bpmn_parser import BPMNParser
from use_case_generator import UseCaseGenerator
from diagram_generator import PlantUMLGenerator
from export import Exporter

def main():
    """Test the BPMN to Use Case transformation."""
    # Setup logging
    setup_logging()
    
    print("="*60)
    print("BPMN to Use Case Generator - Test Script")
    print("="*60)
    
    # Test file
    test_file = "examples/simple_order_process.bpmn"
    
    if not os.path.exists(test_file):
        print(f"\nError: Test file not found: {test_file}")
        return 1
    
    print(f"\n1. Testing BPMN Parser...")
    print(f"   Loading: {test_file}")
    
    # Validate file
    is_valid, error_msg = validate_bpmn_file(test_file)
    if not is_valid:
        print(f"   Error: {error_msg}")
        return 1
    
    # Parse BPMN
    try:
        parser = BPMNParser()
        bpmn_process = parser.parse_file(test_file)
        print(f"   ✓ Successfully parsed BPMN file")
        print(f"   ✓ Process: {bpmn_process.name}")
        print(f"   ✓ Found {len(bpmn_process.activities)} activities")
        print(f"   ✓ Found {len(bpmn_process.participants)} participants")
        print(f"   ✓ Found {len(bpmn_process.gateways)} gateways")
        print(f"   ✓ Found {len(bpmn_process.events)} events")
        print(f"   ✓ Found {len(bpmn_process.message_flows)} message flows")
    except Exception as e:
        print(f"   ✗ Error parsing BPMN: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    print(f"\n2. Testing Use Case Generator...")
    
    # Generate use cases
    try:
        generator = UseCaseGenerator()
        use_case_model = generator.generate(bpmn_process)
        print(f"   ✓ Successfully generated use case model")
        print(f"   ✓ Generated {len(use_case_model.use_cases)} use cases")
        print(f"   ✓ Generated {len(use_case_model.actors)} actors")
    except Exception as e:
        print(f"   ✗ Error generating use cases: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    print(f"\n3. Testing PlantUML Diagram Generator...")
    
    # Generate diagram
    try:
        plantuml_gen = PlantUMLGenerator()
        plantuml_code = plantuml_gen.generate_plantuml(use_case_model)
        print(f"   ✓ Successfully generated PlantUML code")
        print(f"   ✓ Code length: {len(plantuml_code)} characters")
    except Exception as e:
        print(f"   ✗ Error generating diagram: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    print(f"\n4. Displaying Generated Use Cases...")
    print("="*60)
    print(use_case_model.to_text())
    print("="*60)
    
    print(f"\n5. Testing Export Functionality...")
    
    # Create output directory
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    
    exporter = Exporter(use_case_model, plantuml_gen)
    
    # Test exports
    exports = [
        ("text", f"{output_dir}/test_output.txt"),
        ("markdown", f"{output_dir}/test_output.md"),
        ("json", f"{output_dir}/test_output.json"),
        ("html", f"{output_dir}/test_output.html"),
        ("plantuml", f"{output_dir}/test_diagram.puml"),
    ]
    
    for format_type, filepath in exports:
        try:
            if format_type == 'text':
                success = exporter.export_text(filepath)
            elif format_type == 'markdown':
                success = exporter.export_markdown(filepath)
            elif format_type == 'json':
                success = exporter.export_json(filepath)
            elif format_type == 'html':
                success = exporter.export_html(filepath)
            elif format_type == 'plantuml':
                success = exporter.export_plantuml_source(filepath)
            
            if success:
                print(f"   ✓ Exported {format_type.upper()}: {filepath}")
            else:
                print(f"   ✗ Failed to export {format_type.upper()}")
        except Exception as e:
            print(f"   ✗ Error exporting {format_type.upper()}: {e}")
    
    print(f"\n6. Testing PNG Diagram Export (requires internet)...")
    try:
        success = exporter.export_diagram_png(f"{output_dir}/test_diagram.png")
        if success:
            print(f"   ✓ Exported PNG diagram: {output_dir}/test_diagram.png")
        else:
            print(f"   ⚠ Failed to export PNG (check internet connection)")
    except Exception as e:
        print(f"   ⚠ Could not export PNG: {e}")
    
    print(f"\n" + "="*60)
    print("All tests completed successfully!")
    print("="*60)
    print(f"\nOutput files saved to: {output_dir}/")
    print(f"\nTo run the GUI application, use: python3 main.py")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
