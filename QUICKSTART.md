# Quick Start Guide

## Using the Web Application

### Online (After Deployment)

1. Visit your deployed GitHub Pages URL: `https://YOUR-USERNAME.github.io/YOUR-REPO-NAME/`
2. Upload a BPMN file (drag & drop or click to browse)
3. Click "Generate Use Cases"
4. View the results in three tabs:
   - **Use Cases**: Detailed descriptions of each use case
   - **PlantUML Diagram**: Diagram code (can be rendered)
   - **BPMN Structure**: Parsed BPMN elements
5. Export results in various formats:
   - Text (.txt)
   - Markdown (.md)
   - JSON (.json)
   - PlantUML (.puml)

### Local Testing

To test the website locally before deployment:

```bash
# Navigate to the project directory
cd /path/to/UseCaseGeneratorfromBPMDiagram

# Start a local web server
python3 -m http.server 8000

# Open your browser and visit:
# http://localhost:8000/
```

## Using the Desktop Application

### Installation

```bash
# Install Python dependencies
pip install -r requirements.txt
```

### Running

```bash
# Start the application
python3 main.py
```

### Usage

1. Click "Open BPMN" to load a BPMN file
2. Click "Generate Use Cases"
3. Export in multiple formats including PNG and SVG

## Example BPMN File

An example BPMN file is included at:
```
examples/simple_order_process.bpmn
```

You can use this to test the application.

## Creating Your Own BPMN Files

You can create BPMN files using tools like:
- [bpmn.io](https://bpmn.io/) - Free online BPMN modeler
- [Camunda Modeler](https://camunda.com/download/modeler/) - Desktop BPMN editor
- [Bizagi Modeler](https://www.bizagi.com/en/products/modeler) - Free BPMN tool

Make sure to save/export as BPMN 2.0 XML format.

## What Gets Generated?

For each BPMN activity, the tool creates a use case with:

- **Use Case Name**: From the activity name
- **Actors**: From BPMN participants/lanes
- **Trigger**: From start events
- **Pre-conditions**: From gateways and dependencies
- **Scenario**: Step-by-step actions from flows
- **Post-condition**: From end states (if applicable)

## Tips for Best Results

1. **Use Clear Names**: Give your BPMN activities, participants, and flows descriptive names
2. **Include Participants**: Define pools or lanes to identify actors
3. **Add Message Flows**: Show interactions between participants
4. **Use Gateways**: Add decision points with labeled conditions
5. **Include Start Events**: Help identify triggers for use cases

## Browser Compatibility

The web application works best in modern browsers:
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Privacy & Security

The web application processes everything in your browser. Your BPMN files are:
- NOT uploaded to any server
- Processed entirely client-side
- Only sent to PlantUML web service when rendering diagrams (optional)

## Troubleshooting

### "Invalid XML" Error

- Check that your file is valid BPMN 2.0 XML
- Try opening in a BPMN editor to validate
- Look for XML syntax errors

### No Use Cases Generated

- Ensure your BPMN has activities (tasks)
- Check that the BPMN namespace is correct
- Verify the file is BPMN 2.0 format

### Diagram Won't Render

- Check internet connection (uses PlantUML web service)
- Try copying the PlantUML code and pasting at [plantuml.com](https://plantuml.com)
- Verify no syntax errors in generated code

## Getting Help

1. Check the full [README.md](README.md) for detailed information
2. Review [DEPLOYMENT.md](DEPLOYMENT.md) for GitHub Pages setup
3. Look at example files in `examples/` folder

## Next Steps

- Deploy to GitHub Pages (see [DEPLOYMENT.md](DEPLOYMENT.md))
- Customize the styling in `styles.css`
- Add your own example BPMN files
- Share the tool with your team
