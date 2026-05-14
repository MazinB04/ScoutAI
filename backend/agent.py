from typing import Dict, Any, List
from backend.search import SearchTool
from backend.vector_store import VectorStore
from backend.summarizer import Summarizer
from backend.utils import logger
import asyncio

class ResearchAgent:
    def __init__(self):
        self.search_tool = SearchTool()
        self.vector_store = VectorStore()
        self.summarizer = Summarizer()

    async def execute_research(self, query: str) -> Dict[str, Any]:
        """Orchestrates the full research workflow."""
        logger.info(f"Starting research execution for query: {query}")
        
        # 1. Planning Step
        sub_queries = await self.summarizer.plan_research(query)
        # Always include the original query as well
        if query not in sub_queries:
            sub_queries.insert(0, query)
        
        logger.info(f"Generated search queries: {sub_queries}")
        
        # 2. Search & Context Aggregation Step
        all_results = []
        seen_urls = set()
        
        # Optional: Clear vector store for fresh research memory (per query)
        # self.vector_store.clear() 
        
        for sub_query in sub_queries[:3]: # Limit to top 3 to avoid too many requests
            results = self.search_tool.search(sub_query)
            for res in results:
                if res['url'] not in seen_urls:
                    seen_urls.add(res['url'])
                    all_results.append(res)
                    
        logger.info(f"Aggregated {len(all_results)} unique sources.")
        
        # 3. Vector Storage (Memory) Step
        if all_results:
            texts = [res['content'] for res in all_results]
            metadatas = [{"title": res['title'], "url": res['url']} for res in all_results]
            self.vector_store.add_texts(texts, metadatas)
            
        # Optional: We could do a vector search here if we have too much context,
        # but for MVP we can pass all results to the LLM (or top N).
        top_context = all_results[:10] # LLM context window safety
        
        # 4. Report Generation Step
        report = await self.summarizer.generate_report(query, top_context)
        
        return {
            "query": query,
            "sub_queries": sub_queries,
            "sources": all_results,
            "report": report
        }
