"""
搜索工具模块
支持多种搜索后端：Bing（免费，国内可用）、DuckDuckGo、Tavily（付费）
"""

import os
import re
import urllib.parse
from typing import List
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup

load_dotenv()


def _get_search_backend() -> str:
    return os.getenv("SEARCH_BACKEND", "bing").lower()


def search_web_bing(query: str, max_results: int = 5) -> list[dict]:
    """使用必应搜索（国内可正常访问）

    Args:
        query: 搜索关键词
        max_results: 最大返回结果数

    Returns:
        搜索结果列表，每条结果包含 title, url, content
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }
    encoded_query = urllib.parse.quote(query)
    url = f"https://cn.bing.com/search?q={encoded_query}&count={max_results * 2}&setlang=zh-CN"

    try:
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        raise RuntimeError(f"必应搜索请求失败: {e}")

    soup = BeautifulSoup(resp.text, "html.parser")
    results = []

    for li in soup.select("li.b_algo"):
        title_tag = li.select_one("h2 a")
        if not title_tag:
            continue
        title = title_tag.get_text(strip=True)
        href = title_tag.get("href", "")

        content_parts = []
        for p in li.select("p, .b_caption p"):
            text = p.get_text(strip=True)
            if text:
                content_parts.append(text)
        content = " ".join(content_parts)

        if title and content:
            results.append({
                "title": title,
                "url": href,
                "content": content,
            })

        if len(results) >= max_results:
            break

    return results


def search_web_ddg(query: str, max_results: int = 5) -> list[dict]:
    """使用 DuckDuckGo 搜索（国内可能超时）

    Args:
        query: 搜索关键词
        max_results: 最大返回结果数

    Returns:
        搜索结果列表
    """
    from duckduckgo_search import DDGS

    results = []
    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=max_results):
            results.append({
                "title": r.get("title", ""),
                "url": r.get("href", ""),
                "content": r.get("body", ""),
            })
    return results


def search_web_tavily(query: str, max_results: int = 5) -> list[dict]:
    """使用 Tavily 付费搜索

    Args:
        query: 搜索关键词
        max_results: 最大返回结果数

    Returns:
        搜索结果列表
    """
    from tavily import TavilyClient

    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key or api_key == "your_tavily_api_key_here":
        raise ValueError("Tavily API Key 未配置，请设置 TAVILY_API_KEY 环境变量")

    client = TavilyClient(api_key=api_key)
    response = client.search(query=query, max_results=max_results, search_depth="advanced")

    results = []
    for item in response.get("results", []):
        results.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "content": item.get("content", ""),
        })
    return results


def search_web(query: str, max_results: int = 5) -> list[dict]:
    """统一的搜索接口，根据配置自动选择后端

    Args:
        query: 搜索关键词
        max_results: 最大返回结果数

    Returns:
        搜索结果列表
    """
    backend = _get_search_backend()

    if backend == "tavily":
        return search_web_tavily(query, max_results)
    elif backend == "duckduckgo":
        return search_web_ddg(query, max_results)
    else:
        return search_web_bing(query, max_results)


def batch_search(queries: List[str], max_results_per_query: int = 5) -> list[dict]:
    """批量执行多关键词搜索，自动 URL 去重

    Args:
        queries: 搜索关键词列表
        max_results_per_query: 每个关键词最大返回结果数

    Returns:
        去重后的搜索结果列表，最多保留15条
    """
    all_results = []
    seen_urls = set()

    for query in queries:
        try:
            results = search_web(query, max_results=max_results_per_query)
            for item in results:
                url = item.get("url", "")
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    all_results.append(item)
        except Exception as e:
            print(f"搜索 '{query}' 时出错: {e}")
            continue

    return all_results[:15]