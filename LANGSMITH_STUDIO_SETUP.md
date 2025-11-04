# LangSmith Studio Local Development Setup

Complete guide for setting up LangGraph Studio with LangSmith for local development and debugging.

## Overview

LangSmith Studio provides a powerful visual interface for developing and debugging LangGraph applications locally. This setup allows you to:

- Develop with hot-reload (automatic restart on code changes)
- Debug with breakpoints and step-through execution
- Visualize graph execution in real-time
- Test with various inputs and configurations
- Monitor performance and state changes

## Prerequisites

1. LangSmith account (free tier available at https://smith.langchain.com)
2. Python 3.11+
3. Project with LangGraph configuration (langgraph.json)
4. OpenAI API key configured

## Installation

### Method 1: Using pip (Recommended)

```bash
# Install LangGraph CLI with in-memory server support
pip install -U "langgraph-cli[inmem]"
```

### Method 2: Using uv

```bash
# Install with uv package manager
uv add langgraph-cli[inmem]
```

### Method 3: Using npm

```bash
# Install via npm (requires Node.js)
npx @langchain/langgraph-cli dev
```

## Configuration

### Step 1: LangSmith API Key

1. Sign up at https://smith.langchain.com
2. Navigate to Settings → API Keys
3. Generate a new API key
4. Copy the key (format: `lsv2_pt_...`)

### Step 2: Update Environment Variables

Edit your `.env` file:

```bash
# LangSmith Configuration
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_your-api-key-here
LANGCHAIN_PROJECT=enterprise-chatbot-dev
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com

# Optional: Disable tracing if you don't want data sent to LangSmith
# LANGSMITH_TRACING=false
```

### Step 3: Verify langgraph.json

Ensure your `langgraph.json` is properly configured:

```json
{
  "dependencies": ["."],
  "graphs": {
    "enterprise_chatbot": "./enterprise_graph.py:create_enterprise_graph"
  },
  "env": ".env"
}
```

## Starting the Development Server

### Basic Start

```bash
# Start development server with hot-reload
langgraph dev
```

Expected output:
```
Starting LangGraph API server...
Ready!
- API: http://localhost:2024
```

The server runs in watch mode and automatically restarts when you modify code.

### Start with Tunnel (for Safari or Remote Access)

Safari blocks localhost connections. Use tunnel mode:

```bash
langgraph dev --tunnel
```

This provides a secure public URL for accessing Studio.

### Start with Debugging Support

For breakpoint debugging:

```bash
# Install debugpy
pip install debugpy

# Start with debug port
langgraph dev --debug-port 5678
```

### Start on Custom Port

```bash
# Use custom port instead of default 2024
langgraph dev --port 3000
```

## Accessing Studio

### Method 1: Direct URL

Navigate to:
```
https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

### Method 2: LangSmith UI

1. Go to https://smith.langchain.com
2. Navigate to "Deployments" section
3. Click "Connect to Local Server"
4. Enter base URL: `http://127.0.0.1:2024`
5. Click "Connect"

## Studio Features

### 1. Interactive Playground

Test your graph with various inputs:

```json
{
  "messages": [
    {
      "role": "user",
      "content": "Hello! Can you help me?"
    }
  ],
  "user_id": "studio_test",
  "session_id": "dev_session_001"
}
```

### 2. Visual Graph Representation

- View complete graph structure
- See conditional routing paths
- Identify interruption points (HITL)
- Understand node connections

### 3. State Inspector

- View state at each step
- Compare state changes
- Export state snapshots
- Debug state transitions

### 4. Execution Timeline

- Real-time execution tracking
- Per-node timing information
- Token usage metrics
- Error identification

### 5. Hot Reload

When you modify code:
1. Save the file
2. Server automatically detects changes
3. Graph reloads
4. Test immediately

No manual restart needed!

## Debugging with Breakpoints

### Setup (VS Code)

1. Install debugpy:
   ```bash
   pip install debugpy
   ```

2. Start server with debugging:
   ```bash
   langgraph dev --debug-port 5678
   ```

3. Create `.vscode/launch.json`:
   ```json
   {
     "version": "0.2.0",
     "configurations": [
       {
         "name": "Attach to LangGraph",
         "type": "python",
         "request": "attach",
         "connect": {
           "host": "localhost",
           "port": 5678
         },
         "pathMappings": [
           {
             "localRoot": "${workspaceFolder}",
             "remoteRoot": "."
           }
         ]
       }
     ]
   }
   ```

4. Set breakpoints in your code
5. Attach debugger (F5 or Debug → Start Debugging)
6. Execute graph in Studio
7. Debugger pauses at breakpoints

### Setup (PyCharm)

1. Install debugpy:
   ```bash
   pip install debugpy
   ```

2. Start server with debugging:
   ```bash
   langgraph dev --debug-port 5678
   ```

3. Configure Remote Debug:
   - Run → Edit Configurations
   - Add New Configuration → Python Remote Debug
   - Host: localhost
   - Port: 5678
   - Click OK

4. Set breakpoints
5. Start debug session
6. Execute in Studio

## Tracing and Monitoring

### Enable Full Tracing

In `.env`:
```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_your-key
LANGCHAIN_PROJECT=enterprise-chatbot-dev
```

### View Traces

1. Execute operations in Studio
2. Go to https://smith.langchain.com
3. Navigate to project: "enterprise-chatbot-dev"
4. View detailed execution traces

Traces include:
- Complete execution path
- Input/output for each step
- LLM calls with prompts and responses
- Token counts and costs
- Timing information
- Error stack traces (if any)

### Disable Tracing (Optional)

To develop without sending data to LangSmith:

```bash
LANGSMITH_TRACING=false
```

Server still runs, but no traces are sent.

## Development Workflow

### Typical Workflow

```bash
# 1. Start development server
langgraph dev

# 2. Open Studio
# https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024

# 3. Test in Playground
# Enter test input, run graph, observe results

# 4. Modify code
# Edit agents/supervisor.py or other files

# 5. Auto-reload
# Server detects changes, reloads automatically

# 6. Test again
# Verify changes in Studio

# 7. View traces
# Check LangSmith for detailed execution traces

# 8. Iterate
# Repeat steps 4-7 until satisfied
```

### Best Practices

1. **Use Descriptive Project Names**
   ```bash
   LANGCHAIN_PROJECT=chatbot-feature-xyz
   ```

2. **Test Edge Cases**
   - Invalid inputs
   - Long conversations
   - Rate limiting scenarios
   - Error conditions

3. **Monitor Performance**
   - Check execution times
   - Monitor token usage
   - Identify bottlenecks

4. **Use Breakpoints Strategically**
   - Set at conditional branches
   - Before/after LLM calls
   - At state transitions

5. **Version Your Tests**
   - Save successful test inputs
   - Document expected outputs
   - Create regression test suite

## Troubleshooting

### Issue: Server Won't Start

**Error**: `langgraph: command not found`

**Solution**:
```bash
# Reinstall CLI
pip install -U "langgraph-cli[inmem]"

# Verify installation
langgraph --version
```

### Issue: Safari Connection Blocked

**Error**: Safari blocks localhost connections

**Solution**:
```bash
# Use tunnel mode
langgraph dev --tunnel

# Or use Chrome/Firefox instead
```

### Issue: Graph Not Loading in Studio

**Error**: Graph fails to load

**Solution**:
```bash
# Check langgraph.json syntax
cat langgraph.json | python3 -m json.tool

# Verify graph function exists
python3 -c "from enterprise_graph import create_enterprise_graph; print('OK')"

# Check server logs
# Look for error messages in terminal
```

### Issue: Changes Not Reflected

**Error**: Code changes don't trigger reload

**Solution**:
```bash
# Ensure you're in watch mode (default for `langgraph dev`)
# Check if file is saved
# Verify file is not in .gitignore

# Manual restart if needed
# Ctrl+C, then langgraph dev
```

### Issue: Debugging Not Working

**Error**: Breakpoints not hit

**Solution**:
```bash
# Verify debugpy installed
pip list | grep debugpy

# Check port is correct (5678)
# Ensure debugger is attached
# Verify breakpoint in executed code path
```

### Issue: Traces Not Appearing in LangSmith

**Error**: No traces in LangSmith dashboard

**Solution**:
```bash
# Verify environment variables
cat .env | grep LANGCHAIN

# Check API key is valid
# Ensure LANGCHAIN_TRACING_V2=true
# Verify LANGSMITH_TRACING is not set to false

# Test API connection
curl -H "x-api-key: $LANGCHAIN_API_KEY" \
  https://api.smith.langchain.com/info
```

## Advanced Configuration

### Multiple Environments

Create separate `.env` files:

```bash
# .env.dev
LANGCHAIN_PROJECT=chatbot-dev
LANGCHAIN_TRACING_V2=true

# .env.staging
LANGCHAIN_PROJECT=chatbot-staging
LANGCHAIN_TRACING_V2=true

# .env.prod
LANGCHAIN_PROJECT=chatbot-prod
LANGCHAIN_TRACING_V2=true
```

Use specific env file:
```bash
langgraph dev --env .env.dev
```

### Custom Graph Configuration

Override graph configuration:

```bash
# Use different graph
langgraph dev --graph alternative_graph

# Use different config file
langgraph dev --config alternative.json
```

### Performance Profiling

Enable detailed profiling:

```bash
# Set log level
export LOG_LEVEL=DEBUG

# Start with profiling
langgraph dev --verbose
```

## Integration with Production

### Development to Production Flow

```bash
# 1. Develop locally with Studio
langgraph dev

# 2. Test thoroughly
# Use Studio playground and automated tests

# 3. Deploy to staging
# Use Docker or cloud platform

# 4. Monitor with LangSmith
# Same LANGCHAIN_PROJECT for consistency

# 5. Deploy to production
# Update LANGCHAIN_PROJECT to prod
```

### Sharing Development Instance

For team collaboration:

```bash
# Start with tunnel
langgraph dev --tunnel

# Share the tunnel URL with team
# Example: https://abc123.tunnel.example.com
```

Team members can connect Studio to the shared URL.

## Next Steps

After mastering local development:

1. Set up CI/CD pipeline
2. Create comprehensive test suite
3. Deploy to staging environment
4. Configure production monitoring
5. Set up alerting rules

## Resources

- LangSmith Documentation: https://docs.smith.langchain.com
- LangGraph Studio Guide: https://docs.langchain.com/langsmith/quick-start-studio
- LangGraph Documentation: https://langchain-ai.github.io/langgraph/
- GitHub Discussions: https://github.com/langchain-ai/langgraph/discussions

## Quick Reference

```bash
# Start development server
langgraph dev

# Start with tunnel (Safari)
langgraph dev --tunnel

# Start with debugging
langgraph dev --debug-port 5678

# Start on custom port
langgraph dev --port 3000

# Access Studio
https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024

# View traces
https://smith.langchain.com
```

## Summary

LangSmith Studio with local development server provides:

- Visual development interface
- Hot-reload for fast iteration
- Breakpoint debugging support
- Real-time execution traces
- State inspection and debugging
- Performance monitoring
- Team collaboration capabilities

This setup significantly accelerates development and debugging of LangGraph applications.

---

For questions or issues, refer to the official documentation or open an issue on GitHub.
