import ast
import operator as op
import requests
import xml.etree.ElementTree as ET
from urllib.parse import urlparse, parse_qs, unquote
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
}

_ALLOWED = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
    ast.Mod: op.mod,
}


def _number(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED:
        return _ALLOWED[type(node.op)](_number(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED:
        left, right = _number(node.left), _number(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 8:
            raise ValueError("Exponent too large.")
        value = _ALLOWED[type(node.op)](left, right)
        if abs(value) > 1e12:
            raise ValueError("Result exceeds safety limit.")
        return value
    raise ValueError("Unsupported arithmetic expression.")


def calculator(expression: str):
    """Safely evaluate a limited arithmetic expression."""
    if len(expression) > 120:
        raise ValueError("Expression too long.")
    return _number(ast.parse(expression, mode="eval").body)


def _clean_url(href):
    if href.startswith("//"):
        href = "https:" + href

    parsed = urlparse(href)

    if "duckduckgo.com" in parsed.netloc and parsed.path.startswith("/l/"):
        href = parse_qs(parsed.query).get("uddg", [href])[0]

    if href.startswith(("http://", "https://")):
        return unquote(href)

    return None


def _duckduckgo_search(query, max_results):
    response = requests.get(
        "https://html.duckduckgo.com/html/",
        params={"q": query},
        headers=HEADERS,
        timeout=(5, 18),
    )

    if response.status_code != 200:
        raise RuntimeError(f"DuckDuckGo returned HTTP {response.status_code}")

    soup = BeautifulSoup(response.text, "html.parser")
    results = []

    for item in soup.select(".result"):
        anchor = item.select_one(".result__a")
        snippet = item.select_one(".result__snippet")

        if not anchor:
            continue

        url = _clean_url(anchor.get("href", ""))
        title = anchor.get_text(" ", strip=True)

        if url and title:
            results.append({
                "title": title,
                "url": url,
                "snippet": snippet.get_text(" ", strip=True) if snippet else "",
            })

        if len(results) >= max_results:
            break

    if not results:
        raise RuntimeError("DuckDuckGo returned no parseable results.")

    return results


def _google_news_search(query, max_results):
    response = requests.get(
        "https://news.google.com/rss/search",
        params={
            "q": query,
            "hl": "en-IN",
            "gl": "IN",
            "ceid": "IN:en",
        },
        headers=HEADERS,
        timeout=(5, 18),
    )
    response.raise_for_status()

    root = ET.fromstring(response.content)
    results = []

    for item in root.findall(".//item"):
        title = item.findtext("title", default="").strip()
        url = item.findtext("link", default="").strip()
        description = item.findtext("description", default="")

        snippet = BeautifulSoup(description, "html.parser").get_text(" ", strip=True)

        if title and url.startswith(("http://", "https://")):
            results.append({
                "title": title,
                "url": url,
                "snippet": snippet,
            })

        if len(results) >= max_results:
            break

    if not results:
        raise RuntimeError("Google News RSS returned no usable results.")

    return results


def web_search(query: str, max_results: int = 5):
    """Live search with DuckDuckGo primary and Google News RSS fallback."""
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    errors = []

    try:
        return _duckduckgo_search(query, max_results)
    except Exception as exc:
        errors.append(f"DuckDuckGo: {exc}")

    try:
        results = _google_news_search(query, max_results)
        return results
    except Exception as exc:
        errors.append(f"Google News RSS: {exc}")

    raise RuntimeError("All live search providers failed. " + " | ".join(errors))
