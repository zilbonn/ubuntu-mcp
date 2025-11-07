# Ubuntu MCP Server

A simple Model Context Protocol (MCP) server that allows Claude to execute shell commands on your Ubuntu machine.

## 📋 Overview

This MCP server consists of two components:
- **ubuntu_mcp_server.py** - Flask API server that executes commands
- **mcp_client.py** - MCP protocol handler that connects Claude to the server

## 🚀 Installation

### Prerequisites

- Python 3.8+
- pip3
- Ubuntu/Debian-based Linux

### Install Dependencies

```bash
cd /home/zilbon-admin/mcp
pip3 install mcp flask requests --break-system-packages
```

## 📦 Files

```
/home/zilbon-admin/mcp/
├── ubuntu_mcp_server.py    # Flask API server
├── mcp_client.py           # MCP protocol client
└── README.md               # This file
```

## 🔧 Usage

### 1. Start the Server

On your Ubuntu machine using tmux:

```bash
cd /home/zilbon-admin/mcp

# Start a new tmux session
tmux new -s mcp-server

# Run the server
python3 ubuntu_mcp_server.py
```

The server will start on `http://127.0.0.1:5000`

**Tmux Commands:**
- Detach from session: Press `Ctrl+B` then `D`
- List sessions: `tmux ls`
- Reattach to session: `tmux attach -t mcp-server`
- Kill session: `tmux kill-session -t mcp-server`

### 2. Configure Claude Code

Create your MCP configuration file (e.g., `mcp_list.json`):

```json
{
  "mcpServers": {
    "ubuntu-commands": {
      "command": "ssh",
      "args": [
        "-q",
        "-o", "LogLevel=ERROR",
        "mobile-claude",
        "python3 /home/zilbon-admin/mcp/mcp_client.py"
      ]
    }
  }
}
```

**If you have other MCP servers:**

```json
{
  "mcpServers": {
    "kali-tools": {
      "command": "ssh",
      "args": [
        "-q",
        "-o", "LogLevel=ERROR",
        "kali-local",
        "mcp-server --server http://127.0.0.1:5000"
      ]
    },
    "ubuntu-commands": {
      "command": "ssh",
      "args": [
        "-q",
        "-o", "LogLevel=ERROR",
        "mobile-claude",
        "python3 /home/zilbon-admin/mcp/mcp_client.py"
      ]
    }
  }
}
```

### 3. Use Claude Code with MCP

Run Claude Code with your MCP configuration:

```bash
claude --mcp-config mcp_list.json
```

### 4. Test the Connection

In Claude Code, try:
- "Execute `uname -a` on my Ubuntu machine"
- "Run `ls -la /home` on Ubuntu"
- "Check disk space with `df -h`"

## 🧪 Testing

### Test the Flask Server Directly

```bash
# Health check
curl http://localhost:5000/health

# Execute a command
curl -X POST http://localhost:5000/execute \
  -H "Content-Type: application/json" \
  -d '{"command": "ls -la", "timeout": 30}'
```

### Test via SSH (from your local machine)

```bash
# Test SSH connection
ssh mobile-claude "echo 'SSH works'"

# Test MCP client
ssh mobile-claude "python3 /home/zilbon-admin/mcp/mcp_client.py"

# Test full command execution
ssh mobile-claude "curl -X POST http://localhost:5000/execute -H 'Content-Type: application/json' -d '{\"command\": \"whoami\"}'"
```

## 📡 API Endpoints

### Health Check
```
GET /health
```

Returns server status.

### Execute Command
```
POST /execute
Content-Type: application/json

{
  "command": "ls -la",
  "timeout": 300
}
```

**Response:**
```json
{
  "success": true,
  "output": "total 48\ndrwxr-xr-x...",
  "error": "",
  "return_code": 0,
  "timestamp": "2025-11-06T19:30:00"
}
```

## 🔒 Security Notes

⚠️ **Important Security Considerations:**

1. The server runs on `127.0.0.1` (localhost only) - not accessible from network
2. No authentication is implemented - relies on SSH security
3. Can execute ANY command - ensure only trusted users have access
4. For production use, consider:
   - Adding command whitelisting
   - Implementing authentication
   - Using HTTPS
   - Rate limiting
   - Audit logging

## 🛠️ Systemd Service (Optional)

To run the server as a system service:

Create `/etc/systemd/system/ubuntu-mcp.service`:

```ini
[Unit]
Description=Ubuntu MCP Server
After=network.target

[Service]
Type=simple
User=zilbon-admin
WorkingDirectory=/home/zilbon-admin/mcp
ExecStart=/usr/bin/python3 /home/zilbon-admin/mcp/ubuntu_mcp_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable ubuntu-mcp
sudo systemctl start ubuntu-mcp
sudo systemctl status ubuntu-mcp
```

View logs:
```bash
sudo journalctl -u ubuntu-mcp -f
```

## 🐛 Troubleshooting

### Server won't start
```bash
# Check if port 5000 is already in use
sudo netstat -tulpn | grep 5000

# Or use a different port
python3 ubuntu_mcp_server.py --port 5001
```

### Claude Code can't connect
```bash
# Test SSH connection
ssh mobile-claude "echo 'test'"

# Check if server is running
ssh mobile-claude "curl http://localhost:5000/health"

# Test with verbose output
claude --mcp-config mcp_list.json --verbose

# Check MCP configuration file
cat mcp_list.json
```

### Commands timeout
```bash
# Increase timeout in the request
curl -X POST http://localhost:5000/execute \
  -H "Content-Type: application/json" \
  -d '{"command": "sleep 10", "timeout": 600}'
```

### Permission denied errors
```bash
# Ensure scripts are executable
chmod +x /home/zilbon-admin/mcp/*.py

# Check file permissions
ls -la /home/zilbon-admin/mcp/
```

## 📝 Example Commands

```bash
# System information
"Execute uname -a"

# List files
"Run ls -la /home"

# Check disk space
"Show disk usage with df -h"

# Network information
"Get IP address with ip addr show"

# Process list
"Show running processes with ps aux"

# Install a package
"Install htop using apt"

# Check system resources
"Show memory usage with free -h"
```

## 🔄 Updates

To update the server:

```bash
cd /home/zilbon-admin/mcp
# Download new versions of the files
# Restart the server
pkill -f ubuntu_mcp_server.py
python3 ubuntu_mcp_server.py
```

## 📄 License

This is a simple utility script. Use at your own risk.

## 🤝 Support

For issues:
1. Check the troubleshooting section
2. Review server logs: `tail -f server.log`
3. Test components individually (SSH, Flask, MCP client)

## 📚 Additional Resources

- [Model Context Protocol Documentation](https://modelcontextprotocol.io/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Claude Code Documentation](https://docs.claude.com/en/docs/claude-code)
- [Tmux Cheat Sheet](https://tmuxcheatsheet.com/)

---

**Version:** 1.0  
**Last Updated:** November 6, 2025  
**Server Location:** `/home/zilbon-admin/mcp/`  
**SSH Config Name:** `mobile-claude`
