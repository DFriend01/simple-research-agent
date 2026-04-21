import streamlit as st
from dotenv import load_dotenv
from agent import ResearchAgent, MODEL_MAP

load_dotenv()

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background-color: #0f0f0f;
        color: #e8e2d9;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #161616;
        border-right: 1px solid #2a2a2a;
    }

    [data-testid="stSidebar"] h1 {
        font-family: 'DM Serif Display', serif;
        color: #e8e2d9;
        font-size: 1.4rem;
        margin-bottom: 0.25rem;
    }

    /* Inputs */
    .stTextInput input, .stSelectbox select, .stNumberInput input {
        background-color: #1e1e1e !important;
        border: 1px solid #2e2e2e !important;
        color: #e8e2d9 !important;
        border-radius: 6px !important;
        font-family: 'DM Mono', monospace !important;
        font-size: 0.875rem !important;
    }

    .stTextInput input:focus, .stSelectbox select:focus {
        border-color: #c8a96e !important;
        box-shadow: 0 0 0 2px rgba(200, 169, 110, 0.15) !important;
    }

    /* Button */
    .stButton > button {
        background-color: #c8a96e;
        color: #0f0f0f;
        border: none;
        border-radius: 6px;
        font-family: 'DM Sans', sans-serif;
        font-weight: 500;
        font-size: 0.9rem;
        letter-spacing: 0.03em;
        padding: 0.6rem 1.5rem;
        width: 100%;
        transition: background-color 0.2s ease, transform 0.1s ease;
    }

    .stButton > button:hover {
        background-color: #d4b87a;
        transform: translateY(-1px);
    }

    .stButton > button:active {
        transform: translateY(0);
    }

    /* Labels */
    .stSelectbox label, .stNumberInput label,
    .stTextInput label, .stCheckbox label {
        color: #888 !important;
        font-size: 0.75rem !important;
        font-weight: 500 !important;
        letter-spacing: 0.08em !important;
        text-transform: uppercase !important;
    }

    /* Report container */
    .report-container {
        background-color: #161616;
        border: 1px solid #2a2a2a;
        border-radius: 10px;
        padding: 2.5rem 3rem;
        margin-top: 1rem;
        font-family: 'DM Sans', sans-serif;
        line-height: 1.75;
        color: #e8e2d9;
    }

    .report-container h1 {
        font-family: 'DM Serif Display', serif;
        color: #c8a96e;
        font-size: 2rem;
        border-bottom: 1px solid #2a2a2a;
        padding-bottom: 0.75rem;
        margin-bottom: 1.5rem;
    }

    .report-container h2 {
        font-family: 'DM Serif Display', serif;
        color: #e8e2d9;
        font-size: 1.35rem;
        margin-top: 2rem;
    }

    .report-container h3 {
        color: #c8a96e;
        font-size: 1rem;
        font-weight: 500;
        margin-top: 1.5rem;
    }

    .report-container code {
        font-family: 'DM Mono', monospace;
        background: #1e1e1e;
        padding: 0.2em 0.4em;
        border-radius: 4px;
        font-size: 0.85em;
        color: #c8a96e;
    }

    .report-container blockquote {
        border-left: 3px solid #c8a96e;
        margin-left: 0;
        padding-left: 1rem;
        color: #888;
        font-style: italic;
    }

    .report-container hr {
        border: none;
        border-top: 1px solid #2a2a2a;
        margin: 2rem 0;
    }

    /* Step progress */
    .step-item {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        padding: 0.4rem 0;
        font-size: 0.85rem;
        color: #888;
        font-family: 'DM Mono', monospace;
    }

    .step-item.active {
        color: #c8a96e;
    }

    .step-item.done {
        color: #5a8a5a;
    }

    /* Header */
    .main-header {
        font-family: 'DM Serif Display', serif;
        font-size: 2.5rem;
        color: #e8e2d9;
        margin-bottom: 0.25rem;
    }

    .main-subheader {
        color: #555;
        font-size: 0.9rem;
        margin-bottom: 2rem;
        font-family: 'DM Mono', monospace;
        letter-spacing: 0.05em;
    }

    /* Divider */
    .section-divider {
        border: none;
        border-top: 1px solid #2a2a2a;
        margin: 1.5rem 0;
    }

    /* Checkbox */
    .stCheckbox {
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("<h1>⚗️ Research Agent</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#555; font-size:0.8rem; font-family:DM Mono,monospace;'>arxiv-powered • multi-llm</p>", unsafe_allow_html=True)
    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    topic = st.text_input(
        "Research Topic",
        placeholder="e.g. diffusion models for image synthesis",
    )

    provider = st.selectbox(
        "LLM Provider",
        options=list(MODEL_MAP.keys()),
    )

    st.markdown(
        f"<p style='color:#444; font-size:0.72rem; font-family:DM Mono,monospace; margin-top:-0.5rem;'>model: {MODEL_MAP[provider]}</p>",
        unsafe_allow_html=True,
    )

    max_papers = st.number_input(
        "Number of Papers",
        min_value=1,
        max_value=20,
        value=5,
        step=1,
    )

    debug_mode = st.checkbox("Enable Debug Logging", value=False)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
    run_button = st.button("Run Research Agent", disabled=not topic)

    if debug_mode:
        st.markdown(
            "<p style='color:#555; font-size:0.75rem; font-family:DM Mono,monospace;'>📁 logs → debug_logs/</p>",
            unsafe_allow_html=True,
        )


# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown("<div class='main-header'>Research Report</div>", unsafe_allow_html=True)
st.markdown("<div class='main-subheader'>enter a topic → fetch papers → synthesize → review → report</div>", unsafe_allow_html=True)

if not run_button:
    st.markdown(
        "<p style='color:#333; font-size:0.9rem; margin-top:3rem; text-align:center; font-family:DM Mono,monospace;'>"
        "← configure your research query in the sidebar"
        "</p>",
        unsafe_allow_html=True,
    )

if run_button and topic:
    steps = [
        "Fetching papers from ArXiv...",
        "Generating first draft...",
        "Reviewing draft for relevance...",
        "Generating final draft...",
        "Formatting Markdown report...",
    ]
    step_icons = ["📡", "✍️", "🔍", "📝", "📄"]
    current_step = {"index": 0, "label": ""}

    progress_col, _ = st.columns([2, 1])

    with progress_col:
        status_placeholder = st.empty()

        def update_progress(msg: str):
            current_step["label"] = msg
            idx = next((i for i, s in enumerate(steps) if s == msg), 0)
            current_step["index"] = idx

            html = ""
            for i, (step, icon) in enumerate(zip(steps, step_icons)):
                if i < idx:
                    css_class = "done"
                    prefix = "✓"
                elif i == idx:
                    css_class = "active"
                    prefix = "▶"
                else:
                    css_class = ""
                    prefix = "○"
                html += f"<div class='step-item {css_class}'>{prefix} {icon} {step}</div>"

            status_placeholder.markdown(html, unsafe_allow_html=True)

        update_progress(steps[0])

        try:
            agent = ResearchAgent(provider=provider, debug=debug_mode)
            report = agent.run(
                topic=topic,
                max_papers=max_papers,
                progress_callback=update_progress,
            )

            # Show all steps as done
            html = ""
            for step, icon in zip(steps, step_icons):
                html += f"<div class='step-item done'>✓ {icon} {step}</div>"
            status_placeholder.markdown(html, unsafe_allow_html=True)

            st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

            # Download button
            st.download_button(
                label="⬇ Download Report (.md)",
                data=report,
                file_name=f"research_report_{topic[:40].replace(' ', '_')}.md",
                mime="text/markdown",
            )

            st.markdown("<div class='report-container'>", unsafe_allow_html=True)
            st.markdown(report, unsafe_allow_html=False)
            st.markdown("</div>", unsafe_allow_html=True)

        except Exception as e:
            st.error(f"Agent encountered an error: {e}")
            raise
