from langchain.tools import tool
from tavily import TavilyClient
from langchain_core.messages import ToolMessage
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import os
from rich import print
from dotenv import load_dotenv

load_dotenv(dotenv_path="C:\\CODING\\Generative AI\\01_Embedding_Models\\.env")

tavily=TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str) -> str:
    """Perform a web search using Tavily and return titles, URLs, and snippets."""
    response = tavily.search(query=query, max_results=5)
    items = response.get("results", []) if isinstance(response, dict) else response

    if not items:
        return "No results found."

    formatted = []
    i=0
    for item in items:
        i += 1
        if isinstance(item, dict):
            title = item.get("title", "No title")
            url = item.get("url", "No URL")
            snippet = item.get("content", "")
        else:
            title = getattr(item, "title", "No title")
            url = getattr(item, "url", "No URL")
            snippet = getattr(item, "content", getattr(item, "snippet", ""))

        formatted.append(f"{i}. Title: {title}\nURL: {url}\nSnippet: {snippet}")

    return "\n\n".join(formatted)

@tool
def scrape_url(url: str, max_chars: int) -> str:
    """Fetch a webpage and extract its main readable text using BeautifulSoup."""
    max_chars = 300
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return f"Invalid URL: {url}"

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        return f"Failed to fetch {url}: {exc}"

    content_type = response.headers.get("Content-Type", "").lower()
    if "text/html" not in content_type and "xhtml" not in content_type:
        return f"Unsupported content type ({content_type or 'unknown'}) for {url}."

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove non-content elements
    for tag in soup(["script", "style", "noscript", "svg", "header", "footer", "nav", "aside"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title and soup.title.string else "No title"

    # Prefer <main> or <article> when available, otherwise fall back to <body>
    container = soup.find("main") or soup.find("article") or soup.body or soup

    lines = [line.strip() for line in container.get_text(separator="\n").splitlines()]
    cleaned_text = "\n".join(line for line in lines if line)

    if not cleaned_text:
        return f"Title: {title}\nURL: {url}\nContent: No readable text found."

    if len(cleaned_text) > max_chars:
        cleaned_text = cleaned_text[:max_chars].rstrip() + "\n\n[Content truncated]"

    return f"Title: {title}\nURL: {url}\n\n{cleaned_text}"


