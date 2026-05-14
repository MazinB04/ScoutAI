from backend.config import settings
from backend.utils import logger
import openai
import google.generativeai as genai
from typing import List, Dict, Any

class LLMProvider:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        
        if self.provider == "openai":
            if not settings.OPENAI_API_KEY:
                logger.warning("OPENAI_API_KEY is not set!")
            else:
                from openai import AsyncOpenAI
                self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
                logger.info("Initialized OpenAI provider")
        elif self.provider == "gemini":
            if not settings.GEMINI_API_KEY:
                logger.warning("GEMINI_API_KEY is not set!")
            else:
                genai.configure(api_key=settings.GEMINI_API_KEY)
                # Use Gemini 1.5 Pro or Flash, fallback to gemini-pro if needed
                self.gemini_model = genai.GenerativeModel('gemini-1.5-pro-latest')
                logger.info("Initialized Gemini provider")

    async def generate_completion(self, system_prompt: str, user_prompt: str) -> str:
        if self.provider == "openai":
            return await self._openai_completion(system_prompt, user_prompt)
        elif self.provider == "gemini":
            return await self._gemini_completion(system_prompt, user_prompt)
        else:
            return "Error: Unknown LLM provider configured."

    async def _openai_completion(self, system_prompt: str, user_prompt: str) -> str:
        try:
            response = await self.openai_client.chat.completions.create(
                model=settings.DEFAULT_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API Error: {e}")
            return f"Error generating completion: {e}"

    async def _gemini_completion(self, system_prompt: str, user_prompt: str) -> str:
        try:
            full_prompt = f"{system_prompt}\n\nUser Query: {user_prompt}"
            response = await self.gemini_model.generate_content_async(full_prompt)
            return response.text
        except Exception as e:
            logger.error(f"Gemini API Error: {e}")
            return f"Error generating completion: {e}"

class Summarizer:
    def __init__(self):
        self.llm = LLMProvider()

    async def generate_report(self, query: str, context: List[Dict[str, Any]]) -> str:
        """Synthesizes multiple sources into a structured research report with citations."""
        system_prompt = (
            "You are an expert AI Research Assistant. Your task is to write a comprehensive, "
            "structured, and accurate research report based on the provided context.\n"
            "Guidelines:\n"
            "- Synthesize the information logically.\n"
            "- Use markdown formatting (headers, bullet points, bold text).\n"
            "- YOU MUST INCLUDE INLINE CITATIONS corresponding to the sources provided (e.g., [1], [2]).\n"
            "- Add a 'References' section at the end listing the source URLs corresponding to the citations.\n"
            "- If the context does not contain enough information to answer the query, state so clearly."
        )

        context_str = "Context Sources:\n"
        for i, item in enumerate(context):
            context_str += f"Source [{i+1}]:\n"
            context_str += f"Title: {item.get('title', 'N/A')}\n"
            context_str += f"URL: {item.get('url', 'N/A')}\n"
            context_str += f"Content: {item.get('content', 'N/A')}\n\n"

        user_prompt = f"Query: {query}\n\n{context_str}"
        
        logger.info(f"Generating report for query: {query}")
        report = await self.llm.generate_completion(system_prompt, user_prompt)
        return report

    async def plan_research(self, query: str) -> List[str]:
        """Breaks down a complex query into a list of sub-queries."""
        system_prompt = (
            "You are a Research Planner. Break down the user's research query into 2-3 specific "
            "search queries that will help gather comprehensive information.\n"
            "Return ONLY the search queries, separated by newlines."
        )
        logger.info(f"Planning research for: {query}")
        response = await self.llm.generate_completion(system_prompt, query)
        queries = [q.strip("- ") for q in response.split("\n") if q.strip()]
        return queries
