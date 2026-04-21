import os
import logging
from typing import Type, TypeVar, Optional
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from mcp.server.fastmcp import FastMCP

"""

A wrapper that forces the LLM to return structured data matching our
Pydantic models. It ensures the code doesn't crash if the AI tries to "chat" instead
of providing data.

"""

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Type variable for Pydantic models
T = TypeVar("T", bound=BaseModel)

def call_llm(system_prompt: str, user_prompt: str, output_model: Type[T]) -> Optional[T]:
    """
    Invokes the Google Gemini LLM with structured output mapping to a Pydantic model.
    
    Args:
        system_prompt: Instructions for the model's behavior/role.
        user_prompt: The actual input data (e.g., meeting transcript).
        output_model: The Pydantic class to which the response should be mapped.
        
    Returns:
        Optional[T]: An instance of the output_model or None if the call fails.
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        logger.error("GOOGLE_API_KEY is not set in environment variables.")
        return None

    try:
        # Use a stable frontier model for high-quality requirements extraction
        llm = ChatGoogleGenerativeAI(
            model="gemini-3-flash-preview", # Use standard GA model for stability
            google_api_key=api_key,
            temperature=0.1 # Lower temperature for more deterministic/structured output
        )
        
        # Ensure the LLM adheres strictly to the provided Pydantic schema
        structured_llm = llm.with_structured_output(output_model)
        
        messages = [
            ("system", system_prompt),
            ("human", user_prompt),
        ]
        
        logger.info(f"Calling LLM for structured output: {output_model.__name__}")
        return structured_llm.invoke(messages)
        
    except Exception as e:
        logger.error(f"Error during LLM invocation: {e}")
        return None

# Initialize MCP Server for extended model metadata
mcp = FastMCP("GeminiModelInfoServer")

@mcp.tool()
def get_latest_gemini_models() -> str:
    """
    Returns a structured list of the latest Google Gemini LLM models and their use cases.
    Useful for guiding users on model selection within the engineering suite.
    """
    models = [
        {"name": "Gemini 3.1 Pro", "desc": "Complex reasoning, deep coding, and large-scale architectural analysis."},
        {"name": "Gemini-3-flash-preview", "desc": "Balanced performance and speed. Ideal for real-time requirements extraction."},
        {"name": "Gemini 1.5 Pro", "desc": "Proven stability with a 2M token context window for massive documentation."},
    ]
    
    response = "Available Gemini Models for Requirements Engineering:\n\n"
    for m in models:
        response += f"- **{m['name']}**: {m['desc']}\n"
    return response

if __name__ == "__main__":
    mcp.run()
