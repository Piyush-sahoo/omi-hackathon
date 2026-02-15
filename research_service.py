"""
Web research service using SearchApi (SerpAPI).
"""
import os
import requests
from typing import List, Dict, Optional
from openai import OpenAI
from rich.console import Console

console = Console()


class ResearchService:
    """Conduct web research using SearchApi and summarize with OpenAI."""
    
    def __init__(self, searchapi_key: str, openai_api_key: str):
        """Initialize research service."""
        self.searchapi_key = searchapi_key
        self.openai_client = OpenAI(api_key=openai_api_key)
        self.base_url = "https://www.searchapi.io/api/v1/search"
    
    def search_web(self, query: str, num_results: int = 5) -> List[Dict]:
        """
        Search the web using SearchApi.
        
        Args:
            query: Search query
            num_results: Number of results to return
            
        Returns:
            List of search results with title, link, snippet
        """
        try:
            params = {
                "engine": "google",
                "q": query,
                "api_key": self.searchapi_key,
                "num": min(num_results, 10)
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Extract organic results
            results = []
            organic_results = data.get("organic_results", [])
            
            for result in organic_results[:num_results]:
                results.append({
                    "title": result.get("title", ""),
                    "link": result.get("link", ""),
                    "snippet": result.get("snippet", ""),
                    "position": result.get("position", 0)
                })
            
            console.print(f"✅ Found {len(results)} search results", style="green")
            return results
        
        except Exception as e:
            console.print(f"❌ Search error: {str(e)}", style="bold red")
            return []
    
    def summarize_research(self, query: str, depth: str = "quick") -> Dict:
        """
        Research a topic and return AI-generated summary.
        
        Args:
            query: Research topic
            depth: 'quick' (5 results) or 'deep' (10 results)
            
        Returns:
            Dictionary with summary, sources, and raw results
        """
        console.print(f"\n🔍 Researching: {query} (depth: {depth})", style="bold blue")
        
        # Determine number of results based on depth
        num_results = 10 if depth == "deep" else 5
        
        # Search the web
        search_results = self.search_web(query, num_results)
        
        if not search_results:
            return {
                "success": False,
                "error": "No search results found"
            }
        
        # Prepare context for OpenAI
        context = f"Research Query: {query}\n\nSearch Results:\n\n"
        for i, result in enumerate(search_results, 1):
            context += f"{i}. {result['title']}\n"
            context += f"   {result['snippet']}\n"
            context += f"   Source: {result['link']}\n\n"
        
        # Generate summary with OpenAI
        try:
            console.print("🤖 Generating AI summary...", style="yellow")
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": """You are a research assistant. Analyze the search results and create a comprehensive summary.

Include:
1. Key findings and insights
2. Important facts and statistics
3. Different perspectives if applicable
4. Actionable takeaways

Format the summary in clear sections with bullet points where appropriate."""
                    },
                    {
                        "role": "user",
                        "content": context
                    }
                ],
                temperature=0.3
            )
            
            summary = response.choices[0].message.content
            
            console.print("✅ Research summary generated", style="green")
            
            return {
                "success": True,
                "query": query,
                "summary": summary,
                "sources": [{"title": r["title"], "link": r["link"]} for r in search_results],
                "num_sources": len(search_results),
                "raw_results": search_results
            }
        
        except Exception as e:
            console.print(f"❌ Summary generation error: {str(e)}", style="bold red")
            return {
                "success": False,
                "error": str(e),
                "raw_results": search_results
            }
    
    def deep_research(self, topic: str, questions: List[str]) -> Dict:
        """
        Conduct deep research by answering specific questions.
        
        Args:
            topic: Main research topic
            questions: List of specific questions to answer
            
        Returns:
            Dictionary with answers to each question
        """
        console.print(f"\n🔬 Deep research on: {topic}", style="bold blue")
        console.print(f"Questions: {len(questions)}", style="dim")
        
        results = {
            "topic": topic,
            "questions": [],
            "overall_summary": ""
        }
        
        # Research each question
        for i, question in enumerate(questions, 1):
            console.print(f"\n📌 Question {i}/{len(questions)}: {question}", style="cyan")
            
            research = self.summarize_research(f"{topic} {question}", depth="deep")
            
            if research.get("success"):
                results["questions"].append({
                    "question": question,
                    "answer": research["summary"],
                    "sources": research["sources"]
                })
        
        # Generate overall summary
        if results["questions"]:
            all_findings = "\n\n".join([
                f"Q: {q['question']}\nA: {q['answer']}"
                for q in results["questions"]
            ])
            
            try:
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {
                            "role": "system",
                            "content": "Synthesize the research findings into a cohesive overall summary."
                        },
                        {
                            "role": "user",
                            "content": f"Topic: {topic}\n\nFindings:\n{all_findings}\n\nCreate an overall summary:"
                        }
                    ],
                    temperature=0.3
                )
                
                results["overall_summary"] = response.choices[0].message.content
            
            except Exception as e:
                console.print(f"⚠️  Overall summary error: {str(e)}", style="yellow")
        
        return results
