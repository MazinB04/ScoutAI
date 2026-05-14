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

    async def critique_draft(self, query: str, draft: str, context: List[Dict[str, Any]]) -> str:
        system_prompt = (
            "You are a harsh but fair AI Critic. Review the provided research draft against the original query and context sources.\n"
            "Point out any missing information, weak arguments, hallucinations, or formatting issues.\n"
            "Also, evaluate the sources used. Score them conceptually based on Authority (e.g. Wikipedia vs blogs), Recency, and Duplication.\n"
            "If the draft fails to answer the query, relies on poor sources, or contains severe hallucinations, you MUST start your response with 'REJECT:' followed by the reasons.\n"
            "If the draft is perfect and the sources are excellent, just say 'The draft is good.' Otherwise, provide specific feedback for revision."
        )
        user_prompt = f"Query: {query}\n\nDraft:\n{draft}\n\nProvide your critique:"
        logger.info("Critiquing draft...")
        return await self.llm.generate_completion(system_prompt, user_prompt)

    async def revise_draft(self, query: str, draft: str, critique: str, context: List[Dict[str, Any]]) -> str:
        system_prompt = (
            "You are an expert AI Writer. Your task is to revise a research draft based on the critic's feedback.\n"
            "Ensure the final report uses markdown formatting and includes INLINE CITATIONS (e.g., [1]) with a References section at the end."
        )
        user_prompt = f"Original Query: {query}\n\nDraft:\n{draft}\n\nCritic Feedback:\n{critique}\n\nPlease provide the final revised report:"
        logger.info("Revising draft...")
        return await self.llm.generate_completion(system_prompt, user_prompt)

    async def evaluate_report(self, query: str, report: str, context: List[Dict[str, Any]]) -> Dict[str, int]:
        system_prompt = (
            "You are an AI Evaluator. Evaluate the final research report based on the query and context.\n"
            "Provide scores from 1 to 10 for:\n"
            "1. Factuality (Is the information supported by context?)\n"
            "2. Source Quality (Are the sources reputable and used well?)\n"
            "3. Completeness (Does it fully answer the query?)\n"
            "Return EXACTLY in this format:\n"
            "Factuality: <score>\nSource Quality: <score>\nCompleteness: <score>"
        )
        user_prompt = f"Query: {query}\n\nReport:\n{report}"
        logger.info("Evaluating report...")
        response = await self.llm.generate_completion(system_prompt, user_prompt)
        
        scores = {"factuality": 8, "source_quality": 8, "completeness": 8}
        try:
            for line in response.split('\n'):
                if 'Factuality:' in line:
                    scores['factuality'] = int(line.split(':')[1].strip().split('/')[0])
                elif 'Source Quality:' in line:
                    scores['source_quality'] = int(line.split(':')[1].strip().split('/')[0])
                elif 'Completeness:' in line:
                    scores['completeness'] = int(line.split(':')[1].strip().split('/')[0])
        except Exception as e:
            logger.error(f"Error parsing evaluation scores: {e}")
        return scores
