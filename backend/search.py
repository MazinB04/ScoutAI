from tavily import TavilyClient
import requests
from typing import List, Dict, Any
from backend.config import settings
from backend.utils import logger

class SearchTool:
    def __init__(self):
        self.tavily_api_key = settings.TAVILY_API_KEY
        self.serper_api_key = settings.SERPER_API_KEY
        
        if self.tavily_api_key:
            self.tavily_client = TavilyClient(api_key=self.tavily_api_key)
            logger.info("Initialized Tavily Search Client")
        else:
            self.tavily_client = None
            logger.warning("Tavily API Key not found. Will use fallback if configured.")

    def calculate_source_score(self, url: str) -> float:
        """Assigns a reputation score based on the source domain."""
        url_lower = url.lower()
        # High quality academic / official sources
        if any(domain in url_lower for domain in ['arxiv.org', 'openai.com', 'research.google', '.edu', '.gov']):
            return 0.9
        # Social media / unverified content
        elif any(domain in url_lower for domain in ['linkedin.com', 'medium.com', 'twitter.com', 'x.com']):
            return 0.3
        # General company blogs or other sites
        return 0.6

    def search(self, query: str, max_results: int = 5, min_score: float = 0.5) -> List[Dict[str, Any]]:
        """Searches the web using Tavily, with Serper fallback, and filters by source score."""
        results = []
        if self.tavily_client:
            results = self._tavily_search(query, max_results)
        elif self.serper_api_key:
            results = self._serper_search(query, max_results)
        else:
            logger.error("No search API keys configured!")
            return []
            
        # Apply source scoring and filtering
        filtered_results = []
        for res in results:
            score = self.calculate_source_score(res['url'])
            res['score'] = score
            if score >= min_score:
                filtered_results.append(res)
            else:
                logger.info(f"Filtered out low quality source ({score}): {res['url']}")
                
        # Sort by score descending
        filtered_results.sort(key=lambda x: x['score'], reverse=True)
        return filtered_results

    def _tavily_search(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        try:
            logger.info(f"Searching Tavily for: {query}")
            response = self.tavily_client.search(query=query, search_depth="advanced", max_results=max_results)
            results = []
            for item in response.get("results", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "content": item.get("content", ""),
                    "score": item.get("score", 0.0)
                })
            return results
        except Exception as e:
            logger.error(f"Tavily search failed: {e}")
            if self.serper_api_key:
                logger.info("Falling back to Serper API")
                return self._serper_search(query, max_results)
            return []

    def _serper_search(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        try:
            logger.info(f"Searching Serper for: {query}")
            url = "https://google.serper.dev/search"
            payload = {"q": query, "num": max_results}
            headers = {
                'X-API-KEY': self.serper_api_key,
                'Content-Type': 'application/json'
            }
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for item in data.get("organic", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "content": item.get("snippet", ""),
                    "score": 1.0 # default score
                })
            return results
        except Exception as e:
            logger.error(f"Serper search failed: {e}")
            return []
