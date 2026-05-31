
import requests
from bs4 import BeautifulSoup

def web_search(query: str, top_n: int = 3) -> str:
    """
    Very simple 'research' function:
    - If query looks like a URL, try fetching that URL and return <title>.
    - Otherwise, do a basic Bing search via simple GET (not recommended for production),
      but here we will attempt a fallback: query DuckDuckGo's HTML for quick summary.
    NOTE: For production use, integrate a proper Search API (SerpAPI, Google Custom Search, etc.)
    """
    if not isinstance(query, str) or not query.strip():
        return "Error: empty query."

    q = query.strip()
    try:
        # If user provided a URL, try to fetch its title
        if q.startswith("http://") or q.startswith("https://"):
            resp = requests.get(q, timeout=6)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            title = soup.title.string.strip() if soup.title else "No title found"
            return f"URL Title: {title}"

        # Otherwise try a DuckDuckGo simple HTML request (no API key)
        params = {"q": q}
        headers = {"User-Agent": "agentic-ai-demo/1.0"}
        resp = requests.get("https://html.duckduckgo.com/html/", params=params, headers=headers, timeout=6)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        results = []
        for r in soup.select(".result__a")[:top_n]:
            text = r.get_text(strip=True)
            href = r.get("href")
            results.append(f"- {text} | {href}")

        if results:
            return "Search results:\n" + "\n".join(results)
        else:
            return f"No results found for: {q}"

    except Exception as e:
        # Fallback: return a harmless dummy research line for demo purposes
        return f"Fallback research result for '{q}': (demo summary) — could not fetch live results: {e}"
