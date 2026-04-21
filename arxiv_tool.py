import os
import arxiv
import pdfplumber


PAPERS_DIR = "papers"


def fetch_papers(query: str, max_results: int = 5) -> list[dict]:
    """
    Search ArXiv for papers matching the query, download PDFs,
    parse text, and return structured metadata with text file paths.

    Args:
        query: Search query string
        max_results: Number of papers to fetch

    Returns:
        List of dicts with paper metadata and path to parsed text file
    """
    os.makedirs(PAPERS_DIR, exist_ok=True)

    client = arxiv.Client(page_size=5 * max_results, delay_seconds=5)
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance,
    )

    results = []

    for paper in client.results(search):
        arxiv_id = paper.entry_id.split("/")[-1]
        paper_dir = os.path.join(PAPERS_DIR, arxiv_id)
        os.makedirs(paper_dir, exist_ok=True)

        # Download PDF
        pdf_path = os.path.join(paper_dir, f"{arxiv_id}.pdf")
        if not os.path.exists(pdf_path):
            try:
                paper.download_pdf(dirpath=paper_dir, filename=f"{arxiv_id}.pdf")
            except:
                print(f"Failed to download paper {paper.title} (ID: {arxiv_id})")
                continue

        # Parse PDF text
        txt_path = os.path.join(paper_dir, f"{arxiv_id}.txt")
        if not os.path.exists(txt_path):
            try:
                parsed_text = _parse_pdf(pdf_path)
                with open(txt_path, "w", encoding="utf-8") as f:
                    f.write(parsed_text)
            except:
                print(f"Failed to parse paper {paper.title} (ID: {arxiv_id})")
                continue

        results.append({
            "arxiv_id": arxiv_id,
            "title": paper.title,
            "authors": [str(a) for a in paper.authors],
            "abstract": paper.summary,
            "published": paper.published.strftime("%Y-%m-%d"),
            "pdf_url": paper.pdf_url,
            "txt_path": txt_path,
        })

    return results


def _parse_pdf(pdf_path: str) -> str:
    """
    Extract text from a PDF file using pdfplumber.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        Extracted text as a single string
    """
    text_parts = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

    return "\n\n".join(text_parts)
