# macOS Deployment Guide

Complete guide for deploying the FCCS MCP Agentic Server on macOS.

## Prerequisites

### 1. Python 3.10 or Higher

**Using Homebrew (Recommended):**
```bash
brew install python@3.11
```

**Or download from python.org:**
- Download from [python.org](https://www.python.org/downloads/)
- Verify installation:
  ```bash
  python3 --version
  pip3 --version
  ```

### 2. PostgreSQL (Optional but Recommended)

**For Production:**
```bash
brew install postgresql@15
brew services start postgresql@15
```

**For Development (SQLite):**
- No installation needed - SQLite is included with Python

### 3. Git (for cloning repository)

```bash
# Usually pre-installed, but if not:
brew install git
```

Verify installation:
```bash
git --version
```

## Quick Setup

### Option 1: Automated Setup Script

1. **Make scripts executable:**
   ```bash
   chmod +x *.sh
   ```

2. **Run the setup script:**
   ```bash
   ./setup-macos.sh
   ```

   This will:
   - Create a virtual environment
   - Install all dependencies
   - Create `.env` file from template
   - Initialize the database (if PostgreSQL is configured)

### Option 2: Manual Setup

#### Step 1: Clone or Navigate to Project

```bash
cd ~/path/to/fccs-mcp-ag-server-macos
```

#### Step 2: Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -e .
```

#### Step 4: Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your settings (use your preferred editor)
nano .env
# or
open -a TextEdit .env
```

**Minimum Configuration:**
- Set `FCCS_MOCK_MODE=true` for development/testing
- Configure `DATABASE_URL` (SQLite for dev, PostgreSQL for production)

#### Step 5: Initialize Database

**For PostgreSQL:**
```bash
python scripts/init_db.py
```

**For SQLite:**
- Database will be created automatically on first run
- No initialization needed

#### Step 6: Verify Installation

```bash
# Test connection
python scripts/test_connection.py

# Test MCP server
python -m cli.mcp_server --help
```

## Running the Server

### MCP Server (for Claude Desktop)

```bash
source venv/bin/activate
python -m cli.mcp_server
```

Or use the convenience script:
```bash
./start-mcp-server.sh
```

### Web API Server

```bash
source venv/bin/activate
python -m web.server
```

Or use the convenience script:
```bash
./start-server.sh
```

Server will be available at: `http://localhost:8080`

### Interactive CLI

```bash
source venv/bin/activate
python -m cli.main
```

## macOS LaunchAgent (Optional)

To run as a background service on macOS, create a LaunchAgent:

1. **Create plist file:**
   ```bash
   nano ~/Library/LaunchAgents/com.fccs.mcp.server.plist
   ```

2. **Add configuration:**
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
   <plist version="1.0">
   <dict>
       <key>Label</key>
       <string>com.fccs.mcp.server</string>
       <key>ProgramArguments</key>
       <array>
           <string>/path/to/venv/bin/python</string>
           <string>-m</string>
           <string>web.server</string>
       </array>
       <key>WorkingDirectory</key>
       <string>/path/to/fccs-mcp-ag-server-macos</string>
       <key>RunAtLoad</key>
       <true/>
       <key>KeepAlive</key>
       <true/>
       <key>StandardOutPath</key>
       <string>/tmp/fccs-mcp-server.log</string>
       <key>StandardErrorPath</key>
       <string>/tmp/fccs-mcp-server.error.log</string>
       <key>EnvironmentVariables</key>
       <dict>
           <key>FCCS_MOCK_MODE</key>
           <string>true</string>
       </dict>
   </dict>
   </plist>
   ```

3. **Load the service:**
   ```bash
   launchctl load ~/Library/LaunchAgents/com.fccs.mcp.server.plist
   ```

4. **Start the service:**
   ```bash
   launchctl start com.fccs.mcp.server
   ```

5. **Check status:**
   ```bash
   launchctl list | grep fccs
   ```

6. **Stop the service:**
   ```bash
   launchctl stop com.fccs.mcp.server
   ```

7. **Unload the service:**
   ```bash
   launchctl unload ~/Library/LaunchAgents/com.fccs.mcp.server.plist
   ```

## Claude Desktop Configuration

1. **Open Claude Desktop config file:**
   ```bash
   nano ~/Library/Application\ Support/Claude/claude_desktop_config.json
   ```

   Or create it if it doesn't exist:
   ```bash
   mkdir -p ~/Library/Application\ Support/Claude
   nano ~/Library/Application\ Support/Claude/claude_desktop_config.json
   ```

2. **Add MCP server configuration:**
   ```json
   {
     "mcpServers": {
       "fccs-agent": {
         "command": "python3",
         "args": ["-m", "cli.mcp_server"],
         "cwd": "/path/to/fccs-mcp-ag-server-macos",
         "env": {
           "FCCS_MOCK_MODE": "true"
         }
       }
     }
   }
   ```

3. **Restart Claude Desktop**

## Troubleshooting

### Python Not Found

**Error:** `python3: command not found`

**Solution:**
- Install Python via Homebrew: `brew install python@3.11`
- Or add Python to PATH in `~/.zshrc` or `~/.bash_profile`:
  ```bash
  export PATH="/usr/local/bin:$PATH"
  ```

### Virtual Environment Activation Fails

**Error:** `source: no such file or directory`

**Solution:**
- Ensure you're using bash or zsh (not fish or other shells)
- Check that venv directory exists: `ls -la venv/`
- Recreate virtual environment: `python3 -m venv venv`

### PostgreSQL Connection Issues

**Error:** `could not connect to server`

**Solutions:**
1. Verify PostgreSQL service is running:
   ```bash
   brew services list | grep postgresql
   ```

2. Start PostgreSQL if not running:
   ```bash
   brew services start postgresql@15
   ```

3. Check connection string in `.env`:
   ```
   DATABASE_URL=postgresql+psycopg://postgres:your_password@localhost:5432/fccs_agent
   ```

4. Test connection:
   ```bash
   psql -U postgres -d fccs_agent
   ```

### Port Already in Use

**Error:** `Address already in use`

**Solution:**
- Change `PORT` in `.env` file
- Or find and stop the process using port 8080:
  ```bash
  lsof -ti:8080 | xargs kill -9
  ```

### Module Not Found Errors

**Error:** `ModuleNotFoundError`

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -e .
```

### Permission Denied on Scripts

**Error:** `Permission denied: ./setup-macos.sh`

**Solution:**
```bash
chmod +x *.sh
```

## Development Workflow

### Daily Startup

```bash
# Navigate to project
cd ~/path/to/fccs-mcp-ag-server-macos

# Activate virtual environment
source venv/bin/activate

# Start server
python -m web.server
```

### Running Scripts

All scripts in the `scripts/` directory can be run directly:

```bash
source venv/bin/activate
python scripts/test_connection.py
python scripts/get_top_10_performers_2025.py
python scripts/show_cache_status.py
```

### Updating Dependencies

```bash
# Activate virtual environment
source venv/bin/activate

# Update dependencies
pip install --upgrade -e .
```

## Production Deployment Checklist

- [ ] Python 3.10+ installed
- [ ] PostgreSQL installed and running
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] `.env` file configured with production credentials
- [ ] Database initialized (`python scripts/init_db.py`)
- [ ] Test connection successful
- [ ] macOS Firewall configured (if needed)
- [ ] LaunchAgent installed (if using background service)
- [ ] Logs directory configured
- [ ] Backup strategy in place

## Next Steps

- See [README.md](README.md) for API documentation
- See [CHATGPT_QUICK_START.md](CHATGPT_QUICK_START.md) for ChatGPT integration
- See [QUICK_DEPLOY.md](QUICK_DEPLOY.md) for Cloud Run deployment

