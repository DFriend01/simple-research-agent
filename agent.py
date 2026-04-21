import os
import aisuite as ai
from arxiv_tool import fetch_papers
from debug_logger import DebugLogger


DRAFT_SYSTEM_PROMPT = """You are an expert research analyst. Your task is to write a comprehensive 
first draft of a research report based on a set of academic papers provided to you. 
Focus on synthesizing the key findings, methodologies, and contributions across all papers. 
Be thorough, academic in tone, and well-structured."""

REVIEW_SYSTEM_PROMPT = """You are a critical research editor. Your task is to review a draft research 
report and evaluate its relevance and completeness against the original research topic. 
Identify: gaps in coverage, off-topic sections, missing key themes, and areas that need 
more depth or clarity. Be specific and constructive in your critique."""

REFINE_SYSTEM_PROMPT = """You are an expert research analyst. Your task is to produce a final, polished 
research report by improving a first draft based on a provided editorial critique. 
Incorporate the feedback fully, ensure all key themes are covered, and maintain a clear, 
academic tone throughout. The final report should be comprehensive and well-structured."""

MODEL_MAP = {
    "OpenAI": "openai:o4-mini-2025-04-16",
    "Claude": "anthropic:claude-sonnet-4-20250514",
    "Gemini": "google:gemini-2.0-flash",
}


class ResearchAgent:
    def __init__(self, provider: str, debug: bool = False):
        """
        Initialize the ResearchAgent.

        Args:
            provider: LLM provider name — one of 'Claude', 'OpenAI', 'Gemini'
            debug: If True, logs each step's output to a file
        """
        self.model = MODEL_MAP[provider]
        self.client = ai.Client()
        self.logger = DebugLogger(debug=debug)

    def run(self, topic: str, max_papers: int = 5, progress_callback=None) -> str:
        """
        Run the full research agent pipeline.

        Args:
            topic: The research topic entered by the user
            max_papers: Number of ArXiv papers to fetch
            progress_callback: Optional callable(step: str) for UI progress updates

        Returns:
            Final formatted Markdown research report
        """
        def _progress(msg):
            if progress_callback:
                progress_callback(msg)

        # Step 1: Fetch papers
        _progress("Fetching papers from ArXiv...")
        papers = fetch_papers(query=topic, max_results=max_papers)
        papers_summary = _format_papers_for_log(papers)
        self.logger.log(1, "fetched_papers", papers_summary)

        # Step 2: Generate first draft
        _progress("Generating first draft...")
        papers_content = _load_papers_content(papers)
        draft_user_prompt = (
            f"Research Topic: {topic}\n\n"
            f"Papers:\n{papers_content}"
        )
        first_draft = self._call_llm(DRAFT_SYSTEM_PROMPT, draft_user_prompt)
        self.logger.log(2, "first_draft", first_draft)

        # Step 3: Review draft
        _progress("Reviewing draft for relevance...")
        review_user_prompt = (
            f"Original Research Topic: {topic}\n\n"
            f"Draft Report:\n{first_draft}"
        )
        critique = self._call_llm(REVIEW_SYSTEM_PROMPT, review_user_prompt)
        self.logger.log(3, "review_critique", critique)

        # Step 4: Generate final draft
        _progress("Generating final draft...")
        refine_user_prompt = (
            f"Original Research Topic: {topic}\n\n"
            f"First Draft:\n{first_draft}\n\n"
            f"Editorial Critique:\n{critique}"
        )
        final_draft = self._call_llm(REFINE_SYSTEM_PROMPT, refine_user_prompt)
        self.logger.log(4, "final_draft", final_draft)

        # Step 5: Format as Markdown report
        _progress("Formatting final Markdown report...")
        report = _format_markdown_report(topic, papers, final_draft)
        self.logger.log(5, "formatted_report", report)

        return report

    def _call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """
        Send a prompt to the selected LLM and return the response text.

        Args:
            system_prompt: The system-level instruction
            user_prompt: The user-level message content

        Returns:
            The LLM's response as a string
        """
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content


def _load_papers_content(papers: list[dict]) -> str:
    """Read and format parsed text from all paper text files."""
    parts = []
    for i, paper in enumerate(papers, 1):
        txt_path = paper["txt_path"]
        try:
            with open(txt_path, "r", encoding="utf-8") as f:
                text = f.read()
        except Exception:
            text = paper["abstract"]

        parts.append(
            f"--- Paper {i}: {paper['title']} ---\n"
            f"Authors: {', '.join(paper['authors'])}\n"
            f"Published: {paper['published']}\n\n"
            f"{text[:8000]}"  # Cap per-paper content to avoid context overflow
        )
    return "\n\n".join(parts)


def _format_papers_for_log(papers: list[dict]) -> str:
    """Format paper metadata for debug logging."""
    lines = []
    for i, p in enumerate(papers, 1):
        lines.append(
            f"{i}. {p['title']}\n"
            f"   Authors: {', '.join(p['authors'])}\n"
            f"   Published: {p['published']}\n"
            f"   ArXiv ID: {p['arxiv_id']}\n"
            f"   PDF URL: {p['pdf_url']}\n"
            f"   Text file: {p['txt_path']}\n"
        )
    return "\n".join(lines)


def _format_markdown_report(topic: str, papers: list[dict], final_draft: str) -> str:
    """Wrap the final draft in a structured Markdown report template."""
    papers_section = ""
    for i, p in enumerate(papers, 1):
        authors = ", ".join(p["authors"])
        papers_section += (
            f"### {i}. {p['title']}\n"
            f"- **Authors:** {authors}\n"
            f"- **Published:** {p['published']}\n"
            f"- **ArXiv ID:** {p['arxiv_id']}\n"
            f"- **PDF:** [{p['pdf_url']}]({p['pdf_url']})\n\n"
            f"> {p['abstract'][:300]}...\n\n"
        )

    report = (
        f"# Research Report: {topic}\n\n"
        f"---\n\n"
        f"## Papers Reviewed\n\n"
        f"{papers_section}"
        f"---\n\n"
        f"## Research Findings\n\n"
        f"{final_draft}\n"
    )
    return report
