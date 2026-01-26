# How to Upload Everything to GitHub

Your repository will contain **both** the web app and desktop app. GitHub Pages will automatically serve only the web files (HTML, CSS, JS) while ignoring the Python files.

## Repository Structure

```
use-case-generator/
├── Web App Files (served by GitHub Pages)
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   ├── bpmn-parser.js
│   ├── use-case-generator.js
│   └── .nojekyll
│
├── Desktop App Files (for download/clone)
│   ├── main.py
│   ├── config.py
│   ├── utils.py
│   ├── requirements.txt
│   ├── bpmn_parser/
│   ├── use_case_generator/
│   ├── diagram_generator/
│   ├── export/
│   └── gui/
│
├── Shared
│   ├── examples/
│   ├── README.md
│   ├── DEPLOYMENT.md
│   └── QUICKSTART.md
│
└── Config
    ├── .gitignore
    └── output/.gitkeep
```

## Upload Method 1: Quick Script (Easiest)

```bash
cd /Users/sdelaney/Documents/UseCaseGeneratorfromBPMDiagram
./SIMPLE_UPLOAD.sh
```

This will upload everything and prompt for confirmation.

## Upload Method 2: Manual Commands

```bash
cd /Users/sdelaney/Documents/UseCaseGeneratorfromBPMDiagram

# Add all files (respects .gitignore)
git add .

# Commit
git commit -m "Add web app and desktop application"

# Add remote
git remote add origin https://github.com/stephendelaney/use-case-generator.git

# Push
git push -u origin main
```

## After Upload: Enable GitHub Pages

1. Go to: https://github.com/stephendelaney/use-case-generator/settings/pages
2. Under "Source":
   - Branch: `main`
   - Folder: `/ (root)`
3. Click "Save"
4. Wait 2-3 minutes for deployment

## How GitHub Pages Works

GitHub Pages will serve **only** these files:
- `index.html` (entry point)
- `styles.css`
- `app.js`
- `bpmn-parser.js`
- `use-case-generator.js`
- `examples/*.bpmn`
- `.nojekyll`

It **ignores** Python files:
- `*.py` files are not served
- Python modules are not served
- The web app doesn't need them

## URLs After Deployment

**Web App:** https://stephendelaney.github.io/use-case-generator/
**Repository:** https://github.com/stephendelaney/use-case-generator

## For Desktop App Users

Users who want the desktop app will:
1. Clone the repository: `git clone https://github.com/stephendelaney/use-case-generator.git`
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `python3 main.py`

## What Gets Uploaded

**Total files:** ~40 files
- Web app: 6 files (HTML, CSS, JS)
- Desktop app: ~15 Python files + modules
- Examples: 2 BPMN files
- Documentation: 3-4 MD files

**What .gitignore excludes:**
- `__pycache__/`
- `.venv/`
- `.DS_Store`
- `output/*` (except .gitkeep)
- Temporary upload guide files

## Testing

**Test Web App:**
- Visit https://stephendelaney.github.io/use-case-generator/
- Upload a BPMN file
- Generate use cases

**Test Desktop App:**
- Clone the repo
- Run `python3 main.py`
- Verify GUI works

## Summary

✅ **One repository** contains both versions
✅ **GitHub Pages** serves only web files automatically
✅ **Users** can clone for desktop app
✅ **Clean separation** via .gitignore and folder structure

Ready to upload? Run `./SIMPLE_UPLOAD.sh`
