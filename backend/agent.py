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

    async def execute_research(self, query: str, mode: str = "balanced") -> Dict[str, Any]:
        """Orchestrates the full research workflow."""
        logger.info(f"Starting research execution for query: {query} (Mode: {mode})")
        
        # 0. Check Agent Memory
        logger.info("Checking agent memory for similar past tasks...")
        past_memories = self.vector_store.search_memory(query, n_results=1)
        memory_context = ""
        if past_memories:
            logger.info("Found relevant past research. Injecting into context.")
            memory_context = f"\n\n[PAST RESEARCH MEMORY]\n{past_memories[0]['content']}\n"
        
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
        
        # Add memory context to top_context if it exists
        if memory_context:
            top_context.append({"title": "Past Agent Memory", "url": "local_memory", "content": memory_context, "score": 1.0})
            
        # 4. Report Generation Step (Writer)
        logger.info("Drafting initial report...")
        draft = await self.summarizer.generate_report(query, top_context)
        
        # 5. Critic Gate (Loop)
        if mode == "fast":
            max_revisions = 0
        elif mode == "research":
            max_revisions = 3
        else: # balanced
            max_revisions = 1
            
        revision_count = 0
        final_report = draft
        critique_history = []
        
        while revision_count < max_revisions:
            logger.info(f"Critic is reviewing the draft (Attempt {revision_count + 1})...")
            critique = await self.summarizer.critique_draft(query, final_report, top_context)
            critique_history.append(critique)
            
            if "REJECT:" in critique.upper():
                logger.info("Critic REJECTED the draft. Forcing revision...")
                final_report = await self.summarizer.revise_draft(query, final_report, critique, top_context)
                revision_count += 1
            elif "The draft is good." in critique:
                logger.info("Critic APPROVED the draft.")
                break
            else:
                logger.info("Critic provided feedback. Revising...")
                final_report = await self.summarizer.revise_draft(query, final_report, critique, top_context)
                revision_count += 1
            
        # 7. Evaluation Step
        logger.info("Evaluating final report...")
        scores = await self.summarizer.evaluate_report(query, final_report, top_context)

        trace = {
            "draft": draft,
            "critiques": critique_history
        }
        
        # 8. Save to Memory
        logger.info("Saving final report to memory...")
        self.vector_store.add_memory(query, final_report)
        
        return {
            "query": query,
            "sub_queries": sub_queries,
            "sources": all_results,
            "report": final_report,
            "scores": scores,
            "trace": trace
        }
