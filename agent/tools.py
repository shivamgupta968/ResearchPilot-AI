import ast
import operator as op
from urllib.parse import quote, urlparse, parse_qs, unquote
import requests
from bs4 import BeautifulSoup

HEADERS={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
_ALLOWED={ast.Add:op.add,ast.Sub:op.sub,ast.Mult:op.mul,ast.Div:op.truediv,ast.Pow:op.pow,ast.USub:op.neg,ast.UAdd:op.pos,ast.Mod:op.mod}

def _number(node):
    if isinstance(node,ast.Constant) and isinstance(node.value,(int,float)): return node.value
    if isinstance(node,ast.UnaryOp) and type(node.op) in _ALLOWED: return _ALLOWED[type(node.op)](_number(node.operand))
    if isinstance(node,ast.BinOp) and type(node.op) in _ALLOWED:
        left,right=_number(node.left),_number(node.right)
        if isinstance(node.op,ast.Pow) and abs(right)>8: raise ValueError("Exponent too large.")
        value=_ALLOWED[type(node.op)](left,right)
        if abs(value)>1e12: raise ValueError("Result exceeds safety limit.")
        return value
    raise ValueError("Unsupported arithmetic expression.")

def calculator(expression: str):
    """Evaluate a strictly limited arithmetic expression without eval/exec."""
    if len(expression)>120: raise ValueError("Expression too long.")
    return _number(ast.parse(expression,mode="eval").body)

def _clean_url(href):
    if href.startswith("//"): href="https:"+href
    parsed=urlparse(href)
    if "duckduckgo.com" in parsed.netloc and parsed.path.startswith("/l/"):
        href=parse_qs(parsed.query).get("uddg",[href])[0]
    if href.startswith("http://") or href.startswith("https://"):
        return unquote(href)
    return None

def web_search(query: str, max_results: int=5):
    """Search the public web live using DuckDuckGo HTML results."""
    response=requests.get("https://html.duckduckgo.com/html/",params={"q":query},headers=HEADERS,timeout=(5,18))
    response.raise_for_status()
    soup=BeautifulSoup(response.text,"html.parser")
    results=[]
    for item in soup.select(".result"):
        a=item.select_one(".result__a")
        snippet=item.select_one(".result__snippet")
        if not a: continue
        url=_clean_url(a.get("href",""))
        title=a.get_text(" ",strip=True)
        if url and title:
            results.append({"title":title,"url":url,"snippet":snippet.get_text(" ",strip=True) if snippet else ""})
        if len(results)>=max_results: break
    if not results:
        raise RuntimeError("Search provider returned no usable results. It may be rate-limiting or changing its HTML.")
    return results
