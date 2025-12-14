# GitHub Setup Guide - macOS

This guide will help you push the FCCS MCP Agentic Server (macOS version) to GitHub.

## Prerequisites

- Git installed (`brew install git` or download from [git-scm.com](https://git-scm.com/downloads))
- GitHub account
- (Optional) GitHub CLI installed (`brew install gh`)

## Option 1: Automated Setup (Recommended)

If you have GitHub CLI installed:

```bash
chmod +x setup-github.sh
./setup-github.sh
```

This script will:
- Check if you're logged in to GitHub
- Create a new repository on GitHub
- Push your code automatically

## Option 2: Manual Setup

### Step 1: Create Repository on GitHub

1. Go to [GitHub.com](https://github.com) and sign in
2. Click the "+" icon in the top right
3. Select "New repository"
4. Repository name: `fccs-mcp-ag-server-macos`
5. Description: "Oracle FCCS MCP Agentic Server - macOS version"
6. Choose Public or Private
7. **DO NOT** initialize with README, .gitignore, or license (we already have these)
8. Click "Create repository"

### Step 2: Connect Local Repository to GitHub

```bash
# Add remote (replace USERNAME with your GitHub username)
git remote add origin https://github.com/USERNAME/fccs-mcp-ag-server-macos.git

# Verify remote
git remote -v
```

### Step 3: Push to GitHub

```bash
# Push to GitHub
git push -u origin main
```

If you get an authentication error, you may need to:
- Use a Personal Access Token instead of password
- Or set up SSH keys

## Option 3: Using SSH (Recommended for Security)

### Step 1: Generate SSH Key (if you don't have one)

```bash
ssh-keygen -t ed25519 -C "your_email@example.com"
```

### Step 2: Add SSH Key to GitHub

```bash
# Copy your public key
cat ~/.ssh/id_ed25519.pub
```

1. Go to GitHub.com → Settings → SSH and GPG keys
2. Click "New SSH key"
3. Paste your public key
4. Save

### Step 3: Add Remote with SSH URL

```bash
# Add remote with SSH URL
git remote add origin git@github.com:USERNAME/fccs-mcp-ag-server-macos.git

# Push
git push -u origin main
```

## Verify Setup

After pushing, verify your repository:

```bash
# Check remote
git remote -v

# View repository on GitHub
open https://github.com/USERNAME/fccs-mcp-ag-server-macos
```

## Troubleshooting

### Authentication Failed

**Error:** `remote: Support for password authentication was removed`

**Solution:**
1. Create a Personal Access Token:
   - GitHub.com → Settings → Developer settings → Personal access tokens → Tokens (classic)
   - Generate new token with `repo` scope
   - Use token as password when pushing

2. Or use SSH (see Option 3 above)

### Branch Name Mismatch

**Error:** `refusing to merge unrelated histories`

**Solution:**
```bash
git pull origin main --allow-unrelated-histories
git push -u origin main
```

### Permission Denied

**Error:** `Permission denied (publickey)`

**Solution:**
- Set up SSH keys (see Option 3)
- Or use HTTPS with Personal Access Token

## Next Steps

After pushing to GitHub:

1. **Add a README badge** (optional):
   ```markdown
   ![macOS](https://img.shields.io/badge/platform-macOS-blue)
   ```

2. **Set up GitHub Actions** (optional):
   - Create `.github/workflows/ci.yml` for automated testing

3. **Add topics/tags** on GitHub:
   - `oracle-fccs`
   - `mcp-server`
   - `macos`
   - `python`

4. **Create releases**:
   ```bash
   git tag -a v1.0.0 -m "Initial macOS release"
   git push origin v1.0.0
   ```

## Repository Structure

Your repository should now contain:
- ✅ macOS setup scripts (`.sh` files)
- ✅ macOS deployment documentation
- ✅ Updated README with macOS instructions
- ✅ All source code
- ✅ Configuration files

## Support

For issues or questions:
- Check [MACOS_DEPLOYMENT.md](MACOS_DEPLOYMENT.md) for deployment help
- Check [README.md](README.md) for general documentation

