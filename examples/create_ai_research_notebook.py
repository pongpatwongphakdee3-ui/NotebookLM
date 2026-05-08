"""
Create an AI Research NotebookLM notebook with sources.

─── Option A: Browser login (simplest) ─────────────────────────────────────
    pip install git+https://github.com/teng-lin/notebooklm-py@main
    notebooklm login                          # opens browser → sign in with Google
    python examples/create_ai_research_notebook.py

─── Option B: Cookie JSON (headless / CI) ──────────────────────────────────
    1. Export cookies from your browser after signing in to notebooklm.google.com
       (e.g. with the "EditThisCookie" extension → export as JSON)
    2. Convert to Playwright storage state:
           python - <<'PY'
           import json, notebooklm.auth as a
           raw = json.load(open("exported_cookies.json"))
           state = a.convert_rookiepy_cookies_to_storage_state(raw)
           open("storage_state.json","w").write(json.dumps(state))
           PY
    3. Set env var and run:
           export NOTEBOOKLM_AUTH_JSON=$(cat storage_state.json)
           python examples/create_ai_research_notebook.py
"""

import asyncio
from pathlib import Path

from notebooklm import NotebookLMClient

NOTEBOOK_TITLE = "AI Research 2026: Prompts, Features, Applications & News"

# Web sources added to the notebook
AI_SOURCES = [
    # Prompt Engineering
    "https://www.promptingguide.ai/",
    "https://www.lakera.ai/blog/prompt-engineering-guide",
    # AI News & Trends
    "https://www.technologyreview.com/2026/04/21/1135643/10-ai-artificial-intelligence-trends-technologies-research-2026/",
    "https://hai.stanford.edu/news/inside-the-ai-index-12-takeaways-from-the-2026-report",
    "https://blogs.microsoft.com/on-the-issues/2026/05/07/the-state-of-global-ai-diffusion-in-2026/",
    "https://www.infoworld.com/article/4108092/6-ai-breakthroughs-that-will-define-2026.html",
    # Agentic AI
    "https://machinelearningmastery.com/7-agentic-ai-trends-to-watch-in-2026/",
    # AI Tools
    "https://www.synthesia.io/post/ai-tools",
]

RESEARCH_DOC = Path(__file__).parent / "ai_research_notebook.md"


async def main():
    async with await NotebookLMClient.from_storage() as client:
        print(f"\nCreating notebook: {NOTEBOOK_TITLE!r}")
        notebook = await client.notebooks.create(NOTEBOOK_TITLE)
        nb_id = notebook.id
        print(f"  ✓ Created: {nb_id}\n")

        # Add the compiled research document as a text source
        if RESEARCH_DOC.exists():
            print("Adding local research document...")
            text = RESEARCH_DOC.read_text(encoding="utf-8")
            await client.sources.add_text(
                nb_id,
                text=text,
                title="AI Research Summary — May 2026",
            )
            print("  ✓ Added research document\n")

        # Add web URLs as sources
        for url in AI_SOURCES:
            print(f"Adding URL: {url}")
            try:
                await client.sources.add_url(nb_id, url)
                print("  ✓ OK")
            except Exception as e:
                print(f"  ✗ Skipped ({e})")
            await asyncio.sleep(1.5)  # avoid rate limiting

        print(f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Notebook ready!

  Set it active:
    notebooklm use {nb_id[:8]}

  Ask questions:
    notebooklm ask "What are the top AI trends in 2026?"
    notebooklm ask "Explain context engineering vs prompt engineering"
    notebooklm ask "Which AI tools are best for research?"

  Generate a podcast:
    notebooklm generate audio
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")


if __name__ == "__main__":
    asyncio.run(main())
