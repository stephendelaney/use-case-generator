#!/bin/bash
# Simple upload script for complete repository

cd /Users/sdelaney/Documents/UseCaseGeneratorfromBPMDiagram

echo "🚀 Uploading to GitHub: use-case-generator"
echo "=========================================="
echo ""

# Initialize git if needed
if [ ! -d ".git" ]; then
    echo "Initializing git repository..."
    git init
    echo ""
fi

# Add/update remote
git remote remove origin 2>/dev/null
git remote add origin https://github.com/stephendelaney/use-case-generator.git

# Fetch existing content from GitHub
echo "Fetching existing content from GitHub..."
git fetch origin

# Check if remote has content
if git show-ref --verify --quiet refs/remotes/origin/main; then
    echo "Remote repository has existing content."
    echo "Merging with local files..."
    git branch -M main
    git merge origin/main --allow-unrelated-histories -m "Merge remote changes"
else
    echo "Remote repository is empty or has no main branch."
    git branch -M main
fi

# Add all files (respecting .gitignore)
git add .

# Show what will be committed
echo ""
echo "Files to be committed:"
git status --short

echo ""
read -p "Continue with commit and push? (y/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    # Commit
    git commit -m "Add complete project: web app and desktop application

- Browser-based web app for GitHub Pages
- Python desktop application with full GUI
- Examples and documentation
- Comprehensive README and guides"

    # Push
    git push -u origin main

    echo ""
    echo "✅ Upload complete!"
    echo ""
    echo "Next steps:"
    echo "1. Go to: https://github.com/stephendelaney/use-case-generator/settings/pages"
    echo "2. Enable GitHub Pages: Source = main branch, folder = / (root)"
    echo "3. Wait 2-3 minutes"
    echo "4. Visit: https://stephendelaney.github.io/use-case-generator/"
else
    echo ""
    echo "❌ Upload cancelled"
fi
