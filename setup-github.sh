#!/bin/bash
# Setup GitHub repository for FCCS MCP Agentic Server - macOS

set -e

echo "========================================"
echo "GitHub Repository Setup"
echo "========================================"
echo ""

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "[ERROR] Git is not installed"
    echo "Install from: https://git-scm.com/downloads"
    exit 1
fi

echo "[OK] Git found"
git --version
echo ""

# Check if we're in a git repo
if [ ! -d ".git" ]; then
    echo "[ERROR] Not a git repository"
    echo "Run 'git init' first"
    exit 1
fi

# Get repository name
REPO_NAME="fccs-mcp-ag-server-macos"
echo "Repository name: $REPO_NAME"
echo ""

# Check if remote already exists
if git remote get-url origin &> /dev/null; then
    echo "[INFO] Remote 'origin' already exists:"
    git remote get-url origin
    echo ""
    read -p "Do you want to update it? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPO_REPLY =~ ^[Yy]$ ]]; then
        echo "Keeping existing remote"
        exit 0
    fi
    git remote remove origin
fi

# Get GitHub username
read -p "Enter your GitHub username: " GITHUB_USERNAME
if [ -z "$GITHUB_USERNAME" ]; then
    echo "[ERROR] GitHub username is required"
    exit 1
fi

echo ""
echo "Choose an option:"
echo "1. Create new repository on GitHub (requires GitHub CLI: gh)"
echo "2. Connect to existing repository"
read -p "Enter choice (1 or 2): " CHOICE

if [ "$CHOICE" = "1" ]; then
    # Check if GitHub CLI is installed
    if ! command -v gh &> /dev/null; then
        echo ""
        echo "[ERROR] GitHub CLI (gh) is not installed"
        echo "Install from: https://cli.github.com/"
        echo ""
        echo "Or create the repository manually on GitHub.com and choose option 2"
        exit 1
    fi
    
    # Check if logged in
    if ! gh auth status &> /dev/null; then
        echo ""
        echo "[INFO] Not logged in to GitHub CLI"
        echo "Logging in..."
        gh auth login
    fi
    
    # Create repository
    echo ""
    echo "Creating repository on GitHub..."
    gh repo create "$REPO_NAME" \
        --public \
        --description "Oracle FCCS MCP Agentic Server - macOS version" \
        --source=. \
        --remote=origin \
        --push
    
    echo ""
    echo "[OK] Repository created and pushed to GitHub!"
    echo "Repository URL: https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    
elif [ "$CHOICE" = "2" ]; then
    # Get repository URL
    read -p "Enter repository URL (e.g., https://github.com/username/repo.git): " REPO_URL
    if [ -z "$REPO_URL" ]; then
        echo "[ERROR] Repository URL is required"
        exit 1
    fi
    
    # Add remote
    echo ""
    echo "Adding remote..."
    git remote add origin "$REPO_URL"
    
    # Push to GitHub
    echo ""
    echo "Pushing to GitHub..."
    git push -u origin main
    
    echo ""
    echo "[OK] Repository connected and pushed to GitHub!"
    echo "Repository URL: $REPO_URL"
else
    echo "[ERROR] Invalid choice"
    exit 1
fi

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Your repository is now on GitHub!"
echo ""

