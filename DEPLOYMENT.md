# Deployment Guide for GitHub Pages

This guide will help you publish the BPMN to Use Case Generator website to GitHub Pages.

## Prerequisites

- A GitHub account
- Basic familiarity with command line operations

## Step-by-Step Deployment

### Step 1: Create a GitHub Repository

1. Go to [GitHub](https://github.com) and sign in
2. Click the "+" icon in the top right and select "New repository"
3. Name your repository (e.g., `UseCaseGeneratorfromBPMDiagram`)
4. Choose "Public" visibility (required for free GitHub Pages)
5. Do NOT initialize with README, .gitignore, or license (we have these already)
6. Click "Create repository"

### Step 2: Initialize Repository and Push Code

Open your terminal in this project directory and run the following commands:

```bash
# Initialize repository (if not already done)
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: BPMN to Use Case Generator web app"

# Add GitHub remote (replace YOUR-USERNAME and YOUR-REPO-NAME)
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Step 3: Enable GitHub Pages

1. Go to your repository on GitHub
2. Click on "Settings" tab
3. Scroll down to the "Pages" section in the left sidebar
4. Under "Source", select:
   - Branch: `main`
   - Folder: `/ (root)`
5. Click "Save"

### Step 4: Wait for Deployment

- GitHub will automatically deploy your site
- This usually takes 1-3 minutes
- You'll see a message: "Your site is published at https://YOUR-USERNAME.github.io/YOUR-REPO-NAME/"

### Step 5: Access Your Website

Your website will be available at:
```
https://YOUR-USERNAME.github.io/YOUR-REPO-NAME/
```

For example: `https://sdelaney.github.io/UseCaseGeneratorfromBPMDiagram/`

## Custom Domain (Optional)

If you want to use a custom domain:

1. Purchase a domain from a domain registrar
2. Edit the `CNAME` file in the root directory and add your domain:
   ```
   usecasegenerator.yourdomain.com
   ```
3. Configure DNS records with your domain registrar:
   - Add a CNAME record pointing to `YOUR-USERNAME.github.io`
4. Commit and push the changes:
   ```bash
   git add CNAME
   git commit -m "Add custom domain"
   git push
   ```
5. In GitHub Settings > Pages, enter your custom domain and click "Save"

## Updating Your Website

To make updates to your website:

1. Make changes to your files locally
2. Commit and push:
   ```bash
   git add .
   git commit -m "Description of changes"
   git push
   ```
3. GitHub Pages will automatically redeploy (usually within 1-3 minutes)

## Files Included in Web Version

The following files are needed for the web version:

- `index.html` - Main HTML structure
- `styles.css` - Styling
- `app.js` - Main application logic
- `bpmn-parser.js` - BPMN XML parsing
- `use-case-generator.js` - Use case generation logic
- `.nojekyll` - Tells GitHub Pages not to use Jekyll
- `CNAME` - Optional custom domain configuration

## Features of the Web Version

The web-based version includes:

- Drag-and-drop BPMN file upload
- Browser-based parsing (no server needed)
- Use case generation following research rules
- PlantUML diagram code generation
- Multiple export formats (Text, Markdown, JSON, PlantUML)
- Diagram rendering via PlantUML web service
- Fully client-side (works offline after initial load)

## Limitations

The web version has these limitations compared to the desktop version:

- Cannot directly export to PNG/SVG (requires PlantUML web service)
- No local PlantUML JAR support
- Browser file size limits may apply to very large BPMN files

## Troubleshooting

### Site not loading

- Wait 5-10 minutes after first deployment
- Check GitHub Actions tab for build errors
- Ensure GitHub Pages is enabled in repository settings
- Verify all files were committed and pushed

### BPMN file not parsing

- Ensure file is valid BPMN 2.0 XML format
- Check browser console for error messages
- Try with the example file in `examples/` folder

### Diagram not rendering

- Check internet connection (requires PlantUML web service)
- Verify PlantUML syntax is valid
- Try copying PlantUML code and testing at plantuml.com

## Support

For issues:
1. Check browser console for errors (F12)
2. Review README.md for usage instructions
3. Verify BPMN file format is correct

## Security Note

All processing happens in the browser. Your BPMN files are never uploaded to a server (except when rendering diagrams via PlantUML's public web service).
