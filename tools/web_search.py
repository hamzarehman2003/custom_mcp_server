from datetime import date
from typing import Optional
import os
from dotenv import load_dotenv

import requests
from typing import Dict, Any, List
from bs4 import BeautifulSoup
from pydantic import BaseModel
from fastmcp import FastMCP

load_dotenv()

mcp = FastMCP(name="UtilityTools")


# class AgeInput(BaseModel):
#     birth_year: Optional[int] = None
#     birth_date: Optional[str] = None


# class AgeOutput(BaseModel):
#     age_years: int
#     exact: bool
#     message: Optional[str]


@mcp.tool()
def web_search(query: str, max_results: int = 2) -> Dict[str, Any]:
    """
    Search the web using Tavily API and scrape content from top URLs.
    
    Args:
        query: Search query
        max_results: Number of top URLs to scrape (default: 2)
        
    Returns:
        Dict with answer, sources, and scraped content
    """
    tavily_api_key = os.getenv("TAVILY_API_KEY")
    if not tavily_api_key:
        return {
            "tool": "web_search",
            "answer": "Tavily API key not configured. Set TAVILY_API_KEY environment variable.",
            "sources": [],
            "scraped_content": []
        }
    
    # Search using Tavily API
    search_url = "https://api.tavily.com/search"
    search_payload = {
        "api_key": tavily_api_key,
        "query": query,
        "search_depth": "basic",
        "include_answer": True,
        "include_raw_content": False,
        "max_results": max_results
    }
    
    try:
        search_response = requests.post(search_url, json=search_payload, timeout=10)
        search_response.raise_for_status()
        search_data = search_response.json()
    except Exception as e:
        return {
            "tool": "web_search",
            "answer": f"Search failed: {str(e)}",
            "sources": [],
            "scraped_content": []
        }
    
    # Extract results and scrape content
    results = search_data.get("results", [])
    sources = []
    scraped_content = []
    
    for result in results[:max_results]:
        url = result.get("url", "")
        title = result.get("title", "")
        content = result.get("content", "")
        
        sources.append({
            "url": url,
            "title": title,
            "snippet": content[:200] + "..." if len(content) > 200 else content
        })
        
        # Scrape additional content from the URL
        try:
            page_response = requests.get(url, timeout=10, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            page_response.raise_for_status()
            
            soup = BeautifulSoup(page_response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text content
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            clean_text = ' '.join(chunk for chunk in chunks if chunk)
            
            # Take first 1000 characters
            scraped_text = clean_text[:1000] + "..." if len(clean_text) > 1000 else clean_text
            
            scraped_content.append({
                "url": url,
                "title": title,
                "content": scraped_text
            })
            
        except Exception as e:
            # If scraping fails, use the snippet from Tavily
            scraped_content.append({
                "url": url,
                "title": title,
                "content": content
            })
    
    # Use Tavily's answer if available, otherwise synthesize from scraped content
    answer = search_data.get("answer", "")
    if not answer and scraped_content:
        answer = f"Based on web search results: {scraped_content[0]['content'][:300]}..."
    
    return {
        "tool": "web_search",
        "answer": answer,
        "sources": sources,
        "scraped_content": scraped_content,
        "query": query
    }
