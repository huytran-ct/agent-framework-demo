# Agent Framework Demo

A multi-agent system built with LangGraph that integrates Confluence (via MCP) and Swagger API analysis.

## Installation

1. **Install dependencies**
   ```bash
   uv sync
   ```

2. **Connect to internal tools (if needed)**
   ```bash
   # Quit any existing telepresence connection
   telepresence quit
   
   # Connect to access internal APIs
   telepresence connect
   ```

3. **Configure MCP settings**
   
   Update `mcp.json` with your Atlassian credentials:
   ```json
   {
     "mcpServers": {
       "mcp-atlassian": {
         "command": "docker",
         "args": [
           "run", "-i", "--rm",
           "-e", "CONFLUENCE_URL",
           "-e", "CONFLUENCE_USERNAME", 
           "-e", "CONFLUENCE_API_TOKEN",
           "-e", "JIRA_URL",
           "-e", "JIRA_USERNAME",
           "-e", "JIRA_API_TOKEN",
           "ghcr.io/sooperset/mcp-atlassian:latest"
         ],
         "env": {
           "CONFLUENCE_URL": "https://your-domain.atlassian.net/wiki",
           "CONFLUENCE_USERNAME": "your-email@domain.com",
           "CONFLUENCE_API_TOKEN": "your_confluence_api_token",
           "JIRA_URL": "https://your-domain.atlassian.net",
           "JIRA_USERNAME": "your-email@domain.com",
           "JIRA_API_TOKEN": "your_jira_api_token"
         }
       }
     }
   }
   ```

4. **Add LLM API key**
   
   Create a `.env` file:
   ```env
   LITELLM_KEY=your_litellm_api_key
   ```

## Running the Swagger Agent Notebook

1. **Start Jupyter**
   ```bash
   uv run jupyter lab
   ```

2. **Open and run `swagger_agent.ipynb`**
   - Execute cells in order
   - The notebook demonstrates multi-agent workflow for:
     - Reading Confluence pages
     - Analyzing Swagger/API schemas
     - Generating cURL examples

## Example Usage

```python
# Get API schema information
response = await graph.ainvoke({
    "messages": [HumanMessage(content="get the input/output schema of endpoint /private/ad_social/video_qualify")]
}, config=config)

# Read Confluence page
response = await graph.ainvoke({
    "messages": [HumanMessage(content="Summarize the page_id=4064935993")]
}, config=config)
```

## Requirements

- Python 3.9+
- Docker (for MCP Atlassian server)
- Valid Confluence/Jira API tokens
