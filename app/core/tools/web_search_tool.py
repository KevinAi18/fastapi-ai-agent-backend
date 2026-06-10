from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool

search = DuckDuckGoSearchRun()

@tool
def web_search(query: str) -> str:
    """Search the web for current information about any topic."""
    try:
        return search.run(query)
    except Exception as e:
        return f"Search failed: {str(e)}"
