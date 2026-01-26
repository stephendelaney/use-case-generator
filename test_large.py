import sys
import os
import logging
from diagram_generator.plantuml_generator import PlantUMLGenerator
from use_case_generator.models import UseCaseModel, UseCase, Actor

# Setup logging
logging.basicConfig(level=logging.INFO)

def main():
    print("Testing Large Diagram Export...")
    
    # Create a large model
    model = UseCaseModel("Large System")
    
    # Add many actors and use cases
    for i in range(200):
        actor = Actor(f"id_actor_{i}", f"Actor {i}")
        model.actors.add(actor)
        
        uc = UseCase(f"id_uc_{i}", f"Use Case {i} with a very long name to increase the size of the payload significantly")
        uc.actors.add(actor)
        model.use_cases.append(uc)
        
    generator = PlantUMLGenerator()
    code = generator.generate_plantuml(model)
    print(f"Generated PlantUML code length: {len(code)}")
    
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    
    png_path = f"{output_dir}/large_diagram.png"
    
    try:
        success = generator.render_to_file(png_path, 'png')
        if success:
            print("✓ Success")
        else:
            print("✗ Failed")
    except Exception as e:
        print(f"✗ Exception: {e}")

if __name__ == "__main__":
    main()
