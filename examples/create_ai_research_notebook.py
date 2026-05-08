"""
Create an AI Research NotebookLM notebook with sources.

Run after authenticating:
    notebooklm login
    python examples/create_ai_research_notebook.py
"""

import asyncio
from pathlib import Path

from notebooklm import NotebookLMClient


NOTEBOOK_TITLE = "AI Research 2026: Prompts, Features, Applications & News"

AI_SOURCES = [
    # Prompt Engineering
    "https://www.promptingguide.ai/",
    "https://www.lakera.ai/blog/prompt-engineering-guide",
    # AI News & Trends
    "https://www.technologyreview.com/2026/04/21/1135643/10-ai-artificial-intelligence-trends-technologies-research-2026/",
    "https://hai.stanford.edu/news/inside-the-ai-index-12-takeaways-from-the-2026-report",
    "https://blogs.microsoft.com/on-the-issues/2026/05/07/the-state-of-global-ai-diffusion-in-2026/",
    # AI Tools & Applications
    "https://www.synthesia.io/post/ai-tools",
    # Agentic AI
    "https://machinelearningmastery.com/7-agentic-ai-trends-to-watch-in-2026/",
]

RESEARCH_DOC = Path(__file__).parent / "ai_research_notebook.md"


async def main():
    async with await NotebookLMClient.from_storage() as client:
        print(f"Creating notebook: {NOTEBOOK_TITLE!r}")
        notebook = await client.notebooks.create(NOTEBOOK_TITLE)
        nb_id = notebook.id
        print(f"  Created: {nb_id}")

        # Add the local research document as a text source
        if RESEARCH_DOC.exists():
            print("Adding local research document...")
            text = RESEARCH_DOC.read_text(encoding="utf-8")
            await client.sources.add_text(
                nb_id,
                text=text,
                title="AI Research Summary 2026",
            )
            print("  Added research document.")

        # Add web URLs as sources
        for url in AI_SOURCES:
            print(f"Adding URL: {url}")
            try:
                await client.sources.add_url(nb_id, url)
                print("  OK")
            except Exception as e:
                print(f"  Skipped ({e})")
            await asyncio.sleep(1)  # be gentle with rate limits

        print(f"\nNotebook ready! Use it with:\n  notebooklm use {nb_id[:8]}")
        print(f"  notebooklm ask 'What are the top AI trends in 2026?'")


if __name__ == "__main__":
    asyncio.run(main())
