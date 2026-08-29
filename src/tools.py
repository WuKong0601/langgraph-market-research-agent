"""Search tool wrapper — supports Tavily (API key) or DuckDuckGo (free fallback)."""
import os
from dotenv import load_dotenv

load_dotenv()


def search_web(query: str, max_results: int = 5) -> str:
    """Search the web and return results as plain text."""
    use_tavily = os.getenv("USE_TAVILY", "true").lower() == "true"
    tavily_key = os.getenv("TAVILY_API_KEY", "")

    if use_tavily and tavily_key and tavily_key != "your_tavily_api_key_here":
        return _tavily_search(query, max_results, tavily_key)
    return _duckduckgo_search(query, max_results)


def _tavily_search(query: str, max_results: int, api_key: str) -> str:
    from tavily import TavilyClient
    client = TavilyClient(api_key=api_key)
    response = client.search(query=query, max_results=max_results)
    results = response.get("results", [])
    return "\n\n".join(
        f"[{i+1}] {r['title']}\nURL: {r['url']}\n{r['content']}"
        for i, r in enumerate(results)
    )


def _duckduckgo_search(query: str, max_results: int) -> str:
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        return "\n\n".join(
            f"[{i+1}] {r['title']}\nURL: {r['href']}\n{r['body']}"
            for i, r in enumerate(results)
        )
    except ImportError:
        raise ImportError(
            "Install duckduckgo-search: pip install duckduckgo-search\n"
            "Or provide a TAVILY_API_KEY in your .env file."
        )
