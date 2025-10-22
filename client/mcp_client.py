from typing import Optional, List, Dict, Any
from pydantic import BaseModel, create_model, Field
from dotenv import load_dotenv
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools

import os


load_dotenv()  # load environment variables from .env
CONFLUENCE_TOKEN =  os.getenv("CONFLUENCE__TOKEN")

def convert_schema_to_pydantic_model(model_name: str, schema: Dict[str, Any]) -> BaseModel:
    """
    Convert a JSON Schema dictionary into a Pydantic BaseModel,
    preserving field descriptions.
    
    Args:
        model_name: Name for the dynamically created model.
        schema: JSON Schema dictionary (expects 'properties' and 'required').
        
    Returns:
        A Pydantic BaseModel class.
    """
    fields = {}
    properties = schema.get("properties", {})
    required_fields = schema.get("required", [])
    
    # Mapping JSON Schema types to Python types.
    type_mapping = {
        "string": str,
        "number": float,
        "integer": int,
        "boolean": bool,
        "object": dict,
        "array": list,
    }
    
    for field_name, field_schema in properties.items():
        json_type = field_schema.get("type", "string")
        if isinstance(json_type, list):
            # If the type is a list, take the first element as the type.
            json_type = json_type[0]
        python_type = type_mapping.get(json_type, str)
        description = field_schema.get("description", "")
        default_value = field_schema.get("default", None)
        
        # If the field is required, use Ellipsis to indicate no default value,
        # and wrap it in Field with the description.
        if field_name in required_fields:
            field_info = Field(..., description=description)
        else:
            field_info = Field(default_value, description=description)
        
        fields[field_name] = (python_type, field_info)
    
    # Dynamically create a Pydantic model with the given fields.
    model = create_model(model_name, **fields)
    return model

class MCPClient:
    def __init__(self, config: Dict[str, Any]):
        # Initialize session and client objects
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()
        self.config = config

    async def connect_to_server(self):
        server_params = StdioServerParameters(
            command=self.config["command"],
            args=self.config["args"],
            env=self.config["env"]
        )
        stdio_transport = await self.exit_stack.enter_async_context(stdio_client(server_params))
        self.stdio, self.write = stdio_transport
        self.session = await self.exit_stack.enter_async_context(ClientSession(self.stdio, self.write))

        await self.session.initialize()

    async def _convert_mcp_tool_to_function(self, tools: List) -> List:
        """
        Convert a list of MCP tools (each with attributes: name, description, inputSchema)
        into a list of LlamaIndex FunctionTool objects.
        """
        function_tools = []

        def make_async_tool_fn(t):
            async def async_tool_fn(**kwargs):
                print(f"Calling tool {t.name} with kwargs: {kwargs}")
                return await self.session.call_tool(t.name, kwargs.get('kwargs', {}))
            return async_tool_fn

        for tool in tools:
            async_fn = make_async_tool_fn(tool)
            function_tools.append(async_fn)

        return function_tools

    async def get_server_tools(self):
        return await load_mcp_tools(self.session)

    async def get_function_tools(self):
        tools = await self.get_server_tools()
        return await self._convert_mcp_tool_to_function(tools)

    async def cleanup(self):
        """Clean up resources"""
        await self.exit_stack.aclose()
