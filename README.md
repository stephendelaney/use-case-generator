# BPMN to Use Case Generator

A tool that transforms Business Process Model and Notation (BPMN) diagrams into Use Case diagrams and descriptions.

This tool implements the transformation rules described in the research paper:
**"From Business Process Models to Use Case Models"** by Estrela Cruz et al.

<<<<<<< HEAD
## 🌐 Web Version (No Installation Required)

**Try it now:** [https://stephendelaney.github.io/use-case-generator/](https://stephendelaney.github.io/use-case-generator/)

The web version runs entirely in your browser - no installation, no server, no Python required!

**Features:**
- ✅ Drag-and-drop BPMN file upload
- ✅ Instant use case generation
- ✅ Export as Text, Markdown, JSON, PlantUML
- ✅ Render diagrams online via PlantUML web service
- ✅ Works on any device with a modern browser

Perfect for quick use cases or when you don't want to install software.

---

## 💻 Desktop Version (Full Features)

For advanced features including direct PNG/SVG export and full offline use, install the Python desktop application:

### Quick Start

```bash
# Clone the repository
git clone https://github.com/stephendelaney/use-case-generator.git
cd use-case-generator

# Install dependencies
pip install -r requirements.txt

# Run the application
python3 main.py
```

### Desktop App Features
=======
## Web Version

Try the live web application: **[Use Case Generator Web App](https://stephendelaney.github.io/use-case-generator/)**

The web version runs entirely in your browser with no server required. Simply upload a BPMN file and generate use cases instantly.

## Desktop Version

A Python desktop application is also available with additional features like direct PNG/SVG export and offline use.

## Features
>>>>>>> origin/main

- **Parse BPMN 2.0 XML files** - Supports standard BPMN elements including activities, participants, gateways, events, and flows
- **Automatic Use Case Generation** - Transforms BPMN elements into structured use cases following research-based rules
- **Use Case Diagram Creation** - Generates UML use case diagrams using PlantUML
- **Multiple Export Formats** - Export as text, Markdown, JSON, HTML, PNG, SVG, or PlantUML source
- **User-Friendly GUI** - Tkinter-based interface with tree view and text display

## Transformation Rules

The application follows these key transformation rules from the research paper:

### Rule 1: Activity → Use Case

Each BPMN activity generates one use case, using the activity name as the use case name.

### Rule 2: Participant → Actor

Each BPMN participant (pool/lane) generates one actor in the use case model.

### Rule 3: Connections → Use Case Descriptions

- **Sequence Flows** → Pre-conditions and post-conditions
- **Message Flows** → Scenario sentences:
  - Incoming: "Receives [data] from [participant]"
  - Outgoing: "Sends [data] to [participant]"
- **Data Associations** → Scenario sentences:
  - Incoming: "Reads information from [data object]"
  - Outgoing: "Sends [data object]"
- **Gateways** → Pre-conditions with condition text
- **Events** → Triggers (e.g., "The time-date September is reached")

## Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Setup

1. **Clone or download** this repository

2. **Install dependencies:**

```bash
pip install -r requirements.txt
```

Required packages:

- `lxml>=4.9.0` - XML parsing
- `plantuml>=0.3.0` - Diagram generation
- `Pillow>=10.0.0` - Image handling

**Note:** The `plantuml` package will automatically install `requests` and `httplib2` for PlantUML server rendering.

## Usage

### Running the Application

```bash
python3 main.py
```

### Step-by-Step Guide

1. **Open a BPMN File**
   - Click "Open BPMN" button or File → Open BPMN File
   - Select a `.bpmn` file
   - The BPMN structure will appear in the left panel

2. **Generate Use Cases**
   - Click "Generate Use Cases" button
   - Use cases and PlantUML code appear in the right panel
   - The application automatically generates both descriptions and diagram code

3. **Export Results**
   - Choose File → Export or click "Export" button
   - Available formats:
     - **Text** (.txt) - Plain text use case descriptions
     - **Markdown** (.md) - Formatted markdown with tables
     - **JSON** (.json) - Structured data format
     - **HTML** (.html) - Styled HTML report
     - **PNG** (.png) - Use case diagram image
     - **SVG** (.svg) - Scalable vector diagram
     - **PlantUML** (.puml) - PlantUML source code

## Example

An example BPMN file is provided in `examples/simple_order_process.bpmn`.

This example demonstrates:

- Two participants (Customer, Order System)
- Multiple activities
- Message flows between participants
- A gateway with conditional flows
- Start and end events

**Generated Use Cases:**

- Submit Order (Customer)
- Process Order (Order System)
- Send Confirmation (Order System, with pre-condition)
- Reject Order (Order System, with pre-condition)

## Project Structure

```text
UseCaseGeneratorfromBPMDiagram/
├── main.py                    # Application entry point
├── config.py                  # Configuration settings
├── utils.py                   # Utility functions
├── requirements.txt           # Python dependencies
├── bpmn_parser/              # BPMN parsing module
│   ├── __init__.py
│   ├── models.py             # BPMN data models
│   └── parser.py             # BPMN XML parser
├── use_case_generator/       # Use case generation module
│   ├── __init__.py
│   ├── models.py             # Use case data models
│   └── generator.py          # Transformation engine
├── diagram_generator/        # Diagram generation module
│   ├── __init__.py
│   └── plantuml_generator.py # PlantUML diagram generator
├── export/                   # Export functionality
│   ├── __init__.py
│   └── exporter.py          # Multi-format exporter
├── gui/                      # GUI components
│   ├── __init__.py
│   ├── main_window.py       # Main application window
│   └── dialogs.py           # Dialog utilities
├── examples/                 # Sample BPMN files
│   └── simple_order_process.bpmn
└── output/                   # Default export directory
```

## Configuration

Edit `config.py` to customize:

- **PlantUML Server/JAR:** Choose between web service or local rendering
- **Window Size:** Adjust initial window dimensions
- **Output Directory:** Change default export location
- **BPMN Namespace:** Modify if using custom BPMN extensions

### PlantUML Configuration

By default, the application uses the PlantUML web service. To use a local PlantUML JAR:

1. Download `plantuml.jar` from [PlantUML.com](https://plantuml.com/download)
2. Place it in the project root directory
3. Edit `config.py`:

```python
USE_PLANTUML_SERVER = False
```

**Note:** Local rendering requires Java to be installed.

## Technical Details

### Supported BPMN Elements

- **Activities:** Task, User Task, Service Task, Send Task, Receive Task, Sub-Process, Call Activity
- **Participants:** Pools and Lanes
- **Gateways:** Exclusive, Parallel, Inclusive, Event-Based, Complex
- **Events:** Start, End, Intermediate, Message, Timer, Error, Signal
- **Flows:** Sequence Flow, Message Flow
- **Data:** Data Objects, Data Associations

### Use Case Description Format

Each generated use case includes:

- **Use Case Name** - From activity name
- **Actors** - Participating actors
- **Trigger** - From start events
- **Pre-condition** - From gateways and dependencies
- **Scenario** - Step-by-step actions from flows
- **Post-condition** - (Optional) From end states

## Limitations

- Sub-processes must be fully expanded for detailed analysis
- Complex gateway conditions may need manual refinement
- Data flow analysis is based on explicit data associations
- Participant identification requires properly structured BPMN pools/lanes

## Research Reference

This application implements the methodology described in:

**Cruz, E. F., Machado, R. J., & Santos, M. Y. (2014).** "From Business Process Models to Use Case Models."  
*Journal of Software Engineering and Applications*, Vol. 7, pp. 1-15.

Key contributions from the paper:

- Rule-based transformation from BPMN to Use Cases
- Natural language generation for use case descriptions
- Mapping of BPMN connections to use case elements
- Traceability between business processes and software requirements

## License

This tool is provided for educational and research purposes.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Support

For issues or questions:

1. Check existing BPMN file format (must be valid BPMN 2.0 XML)
2. Review console logs for detailed error messages
3. Verify all dependencies are installed correctly

## Acknowledgments

- Based on research by Estrela Cruz et al.
- Uses PlantUML for diagram generation
- Built with Python and Tkinter
