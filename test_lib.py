import plantuml
print(f"PlantUML library version: {plantuml.__version__}")
pl = plantuml.PlantUML(url='http://www.plantuml.com/plantuml/png/')

code = """
@startuml
actor User
usecase "Test" as UC1
User --> UC1
@enduml
"""

try:
    print("Attempting to render...")
    raw = pl.processes(code)
    with open('output/library_test.png', 'wb') as f:
        f.write(raw)
    print("Success")
except Exception as e:
    print(f"Error: {e}")
