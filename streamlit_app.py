"""
Streamlit UI for the Multi-Agent Research System.

Production-ready front-end over the LangGraph pipeline defined in
`src/graph/workflow.py` (search -> scrape -> report -> critic).

Run with:
    streamlit run streamlit_app.py
"""

from __future__ import annotations

import os
import uuid
import logging
from datetime import datetime, timezone

import streamlit as st
from dotenv import load_dotenv

from src.config import settings
from src.rate_limit import SlidingWindowRateLimiter

# ---------------------------------------------------------------------------
# Environment & logging
# ---------------------------------------------------------------------------
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("research_ui")

REQUIRED_ENV_VARS = ("MISTRAL_API_KEY", "TAVILY_API_KEY")

# Human-friendly labels + ordering for the pipeline nodes.
NODE_STEPS: list[tuple[str, str]] = [
    ("search_node", "Searching the web"),
    ("scrape_node", "Scraping top source"),
    ("report_node", "Writing the report"),
    ("critic_node", "Reviewing the report"),
]
NODE_LABELS = dict(NODE_STEPS)


# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Multi-Agent Research",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------------------------
# Premium dark theme (custom CSS)
# ---------------------------------------------------------------------------
def inject_theme() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

        :root {
            --bg: #0a0b10;
            --bg-soft: #11131c;
            --card: rgba(255, 255, 255, 0.035);
            --card-border: rgba(255, 255, 255, 0.08);
            --accent: #8b7bff;
            --accent-2: #c77dff;
            --accent-grad: linear-gradient(120deg, #8b7bff 0%, #c77dff 50%, #6ad7ff 100%);
            --text: #ececf1;
            --muted: #9aa0b4;
        }

        /* App background with subtle radial glows */
        .stApp {
            background:
                radial-gradient(900px 500px at 12% -8%, rgba(139, 123, 255, 0.16), transparent 60%),
                radial-gradient(800px 500px at 100% 0%, rgba(106, 215, 255, 0.10), transparent 55%),
                var(--bg);
            color: var(--text);
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        .main .block-container {
            padding-top: 2.6rem;
            max-width: 1080px;
        }

        /* Headings */
        h1, h2, h3, h4 { font-family: 'Inter', sans-serif; letter-spacing: -0.02em; font-weight: 700; }

        .hero-title {
            font-size: 2.7rem;
            font-weight: 800;
            line-height: 1.1;
            background: var(--accent-grad);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 0.4rem;
        }
        .hero-sub { color: var(--muted); font-size: 1.05rem; margin-bottom: 0.5rem; }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0c0e16 0%, #090a0f 100%);
            border-right: 1px solid var(--card-border);
        }
        section[data-testid="stSidebar"] * { color: var(--text); }

        /* Cards / containers with borders */
        div[data-testid="stForm"],
        div[data-testid="stExpander"],
        div[data-testid="stStatusWidget"] {
            background: var(--card) !important;
            border: 1px solid var(--card-border) !important;
            border-radius: 18px !important;
            backdrop-filter: blur(12px);
        }

        /* Text inputs */
        .stTextInput input, .stTextArea textarea {
            background: rgba(255,255,255,0.04) !important;
            border: 1px solid var(--card-border) !important;
            border-radius: 12px !important;
            color: var(--text) !important;
            font-size: 1.02rem !important;
            padding: 0.75rem 1rem !important;
        }
        .stTextInput input:focus {
            border-color: var(--accent) !important;
            box-shadow: 0 0 0 3px rgba(139,123,255,0.18) !important;
        }
        .stTextInput input::placeholder { color: #6b7086 !important; }

        /* Buttons */
        .stButton button, .stDownloadButton button, div[data-testid="stFormSubmitButton"] button {
            border-radius: 12px !important;
            border: 1px solid var(--card-border) !important;
            font-weight: 600 !important;
            transition: transform .12s ease, box-shadow .12s ease, border-color .12s ease;
        }
        div[data-testid="stFormSubmitButton"] button {
            background: var(--accent-grad) !important;
            color: #0b0c12 !important;
            border: none !important;
            font-weight: 700 !important;
            box-shadow: 0 8px 26px rgba(139,123,255,0.32);
        }
        div[data-testid="stFormSubmitButton"] button:hover { transform: translateY(-1px); box-shadow: 0 12px 32px rgba(139,123,255,0.45); }
        .stButton button:hover, .stDownloadButton button:hover { border-color: var(--accent) !important; transform: translateY(-1px); }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid var(--card-border); }
        .stTabs [data-baseweb="tab"] {
            background: transparent; border-radius: 10px 10px 0 0; color: var(--muted);
            padding: 10px 18px; font-weight: 600;
        }
        .stTabs [aria-selected="true"] { color: var(--text) !important; border-bottom: 2px solid var(--accent) !important; }

        /* Result surface */
        .result-card {
            background: var(--card);
            border: 1px solid var(--card-border);
            border-radius: 18px;
            padding: 1.4rem 1.6rem;
            margin-top: 0.4rem;
        }

        /* Badges */
        .badge {
            display: inline-flex; align-items: center; gap: 6px;
            padding: 4px 11px; border-radius: 999px; font-size: 0.78rem; font-weight: 600;
            border: 1px solid var(--card-border);
        }
        .badge-ok { background: rgba(46,204,113,0.12); color: #5ee0a0; border-color: rgba(46,204,113,0.25); }
        .badge-bad { background: rgba(255,99,99,0.12); color: #ff8e8e; border-color: rgba(255,99,99,0.25); }

        code, pre, .stCode { font-family: 'JetBrains Mono', monospace !important; }
        #MainMenu, footer, header { visibility: hidden; }
        hr { border-color: var(--card-border); }
        </style>
        """,
        unsafe_allow_html=True,
    )


inject_theme()


# ---------------------------------------------------------------------------
# Resource loading (cached so the graph compiles only once per process)
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner="Compiling research graph…")
def load_graph():
    """Import and compile the LangGraph workflow exactly once."""
    from src.graph.workflow import final_graph

    logger.info("Research graph compiled and cached.")
    return final_graph


def missing_env_vars() -> list[str]:
    """Return the list of required env vars that are not set."""
    return [name for name in REQUIRED_ENV_VARS if not os.getenv(name)]


@st.cache_resource
def get_limiters() -> dict[str, SlidingWindowRateLimiter]:
    """Process-wide rate limiters, shared across all browser sessions."""
    return {
        "cooldown": SlidingWindowRateLimiter(1, settings.session_cooldown_seconds),
        "session": SlidingWindowRateLimiter(
            settings.session_rate_max, settings.session_rate_window
        ),
        "global": SlidingWindowRateLimiter(
            settings.global_rate_max, settings.global_rate_window
        ),
    }


def check_rate_limit(session_id: str) -> tuple[bool, str]:
    """
    Apply cooldown + per-session + global limits.

    Returns (allowed, message). Checks are ordered cheapest/most-immediate
    first; a hit is only recorded against later limiters once earlier ones pass.
    """
    limiters = get_limiters()

    ok, retry = limiters["cooldown"].acquire(session_id)
    if not ok:
        return False, f"Please wait {retry:.0f}s before running another query."

    ok, retry = limiters["session"].acquire(session_id)
    if not ok:
        mins = retry / 60
        return False, (
            f"Session limit reached ({settings.session_rate_max} runs per "
            f"{settings.session_rate_window // 60} min). Try again in {mins:.1f} min."
        )

    ok, retry = limiters["global"].acquire("global")
    if not ok:
        mins = retry / 60
        return False, (
            f"Service is busy (global limit reached). Try again in {mins:.1f} min."
        )

    return True, ""


# ---------------------------------------------------------------------------
# Core execution
# ---------------------------------------------------------------------------
def run_research(topic: str) -> dict:
    """
    Execute the research pipeline, streaming node-by-node progress to the UI.

    Returns the final accumulated state dict.
    """
    graph = load_graph()
    final_state: dict = {"topic": topic}

    with st.status("Running multi-agent research…", expanded=True) as status:
        completed: set[str] = set()
        try:
            for chunk in graph.stream({"topic": topic}, stream_mode="updates"):
                # `updates` mode yields {node_name: state_delta}
                for node_name, delta in chunk.items():
                    label = NODE_LABELS.get(node_name, node_name)
                    if node_name not in completed:
                        st.write(f"✅ {label}")
                        completed.add(node_name)
                    if isinstance(delta, dict):
                        final_state.update(delta)
            status.update(label="Research complete", state="complete")
        except Exception as exc:  # noqa: BLE001 - surface any backend failure to UI
            logger.exception("Research pipeline failed for topic=%r", topic)
            status.update(label="Research failed", state="error")
            raise RuntimeError(str(exc)) from exc

    return final_state


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []  # list[dict]: {topic, report, feedback, ts}
if "sid" not in st.session_state:
    st.session_state.sid = uuid.uuid4().hex  # stable per-session id for limits
st.session_state.setdefault("processing", False)
st.session_state.setdefault("pending_topic", None)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🧠 Multi-Agent Research")
    st.caption("LangGraph pipeline · search → scrape → write → critique")

    st.markdown("#### Environment")
    for name in REQUIRED_ENV_VARS:
        if os.getenv(name):
            st.markdown(
                f'<span class="badge badge-ok">● {name}</span>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<span class="badge badge-bad">● {name} missing</span>',
                unsafe_allow_html=True,
            )

    st.divider()

    st.markdown("#### History")
    sidebar_busy = st.session_state.get("processing", False)
    if st.session_state.history:
        for i, item in enumerate(reversed(st.session_state.history)):
            if st.button(
                f"📌 {item['topic'][:38]}",
                key=f"hist_{i}",
                use_container_width=True,
                disabled=sidebar_busy,
            ):
                st.session_state.active = item
        if st.button(
            "🗑️ Clear history",
            use_container_width=True,
            disabled=sidebar_busy,
        ):
            st.session_state.history = []
            st.session_state.pop("active", None)
            st.rerun()
    else:
        st.caption("No research runs yet.")


# ---------------------------------------------------------------------------
# Main area
# ---------------------------------------------------------------------------
st.markdown('<div class="hero-title">Research, on autopilot.</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">A team of agents searches the web, reads the best source, '
    "writes a report, and critiques it — all from one prompt.</div>",
    unsafe_allow_html=True,
)

busy = st.session_state.processing

with st.form("research_form", clear_on_submit=False):
    topic = st.text_input(
        "Research topic",
        placeholder="e.g. The impact of LLM agents on software development",
        label_visibility="collapsed",
        disabled=busy,
    )
    submitted = st.form_submit_button(
        "⏳  Research in progress…" if busy else "🚀  Run research",
        use_container_width=True,
        disabled=busy,  # locked while a query is running
    )

if busy:
    st.info("A research query is already running — please wait for it to finish.")

# --- Phase 1: validate + acquire a slot, then flip into the locked state ---
if submitted and not st.session_state.processing:
    topic_clean = (topic or "").strip()
    if missing_env_vars():
        st.error(
            f"Cannot run: missing required environment variables: "
            f"{', '.join(missing_env_vars())}. Add them to your `.env` file."
        )
    elif not topic_clean:
        st.warning("Please enter a topic to research.")
    elif len(topic_clean) > settings.max_topic_length:
        st.warning(
            f"Topic is too long ({len(topic_clean)} chars). "
            f"Keep it under {settings.max_topic_length} characters."
        )
    else:
        allowed, message = check_rate_limit(st.session_state.sid)
        if not allowed:
            st.warning(f"⏱️ {message}")
        else:
            st.session_state.processing = True
            st.session_state.pending_topic = topic_clean
            st.rerun()

# --- Phase 2: run the locked job (button is rendered disabled this run) ---
if st.session_state.processing and st.session_state.pending_topic:
    run_topic = st.session_state.pending_topic
    try:
        state = run_research(run_topic)
        record = {
            "topic": run_topic,
            "report": state.get("report", ""),
            "feedback": state.get("feedback", ""),
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        st.session_state.history.append(record)
        st.session_state.active = record
    except RuntimeError as exc:
        st.error(f"Research failed: {exc}")
    finally:
        st.session_state.processing = False
        st.session_state.pending_topic = None
        st.rerun()


# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
active = st.session_state.get("active")
if active and active.get("report"):
    st.divider()
    st.markdown(f"### 📊 {active['topic']}")
    st.caption(f"Generated at {active['ts']} UTC")

    report_tab, critic_tab = st.tabs(["📝 Report", "🧐 Critic feedback"])

    with report_tab:
        st.markdown('<div class="result-card">', unsafe_allow_html=True)
        st.markdown(active["report"])
        st.markdown("</div>", unsafe_allow_html=True)
        st.download_button(
            "⬇️ Download report (Markdown)",
            data=active["report"],
            file_name=f"report_{active['ts'].replace(':', '-')}.md",
            mime="text/markdown",
        )

    with critic_tab:
        st.markdown('<div class="result-card">', unsafe_allow_html=True)
        if active.get("feedback"):
            st.markdown(active["feedback"])
        else:
            st.info("No critic feedback was produced.")
        st.markdown("</div>", unsafe_allow_html=True)
