"""
streamlit_app.py
----------------
Full-featured Streamlit frontend for the Personalized Network Assistant.

This version calls service functions DIRECTLY (no FastAPI backend required),
making it fully deployable on Streamlit Cloud as a standalone app.

Sections:
  1. Sidebar — User profile (name + interests)
  2. Main — Event description input + Generate button
  3. Results — Conversation starters with 👍/👎 feedback
  4. Fact-Check — Wikipedia lookup widget
  5. History — Expandable previous conversation sessions
  6. Feedback History — Table of all recorded feedback
  7. Session state management for caching and UI coordination
"""

import os
import sys

# ---------------------------------------------------------------------------
# Critical: Add the project root to sys.path so that 'app.services' can be
# imported from the frontend/ subdirectory regardless of the working directory
# from which 'streamlit run' is invoked.
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

# ---------------------------------------------------------------------------
# Page configuration (must be first Streamlit call)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Network Assistant — AI Icebreakers",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS — Aurora dark design system (completely new)
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    /* ══════════════════════════════════════════════════════════════════════
       DESIGN TOKENS
       ══════════════════════════════════════════════════════════════════════ */
    :root {
        --bg-primary: #0a0e1a;
        --bg-secondary: #111827;
        --bg-card: rgba(17, 24, 39, 0.7);
        --bg-card-hover: rgba(31, 41, 55, 0.8);
        --border-subtle: rgba(99, 102, 241, 0.15);
        --border-glow: rgba(99, 102, 241, 0.4);
        --accent-indigo: #6366f1;
        --accent-violet: #8b5cf6;
        --accent-cyan: #06b6d4;
        --accent-emerald: #10b981;
        --accent-rose: #f43f5e;
        --accent-amber: #f59e0b;
        --text-primary: #f1f5f9;
        --text-secondary: rgba(203, 213, 225, 0.7);
        --text-muted: rgba(148, 163, 184, 0.5);
        --radius-sm: 8px;
        --radius-md: 14px;
        --radius-lg: 20px;
        --radius-xl: 28px;
        --shadow-glow: 0 0 30px rgba(99, 102, 241, 0.12);
        --font-main: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        --transition-smooth: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }

    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

    /* ── Global reset ── */
    html, body, [class*="css"] {
        font-family: var(--font-main) !important;
    }

    /* ── Dark canvas with subtle mesh gradient ── */
    .stApp {
        background: var(--bg-primary) !important;
        background-image:
            radial-gradient(ellipse 80% 60% at 10% 20%, rgba(99,102,241,0.08) 0%, transparent 60%),
            radial-gradient(ellipse 60% 50% at 90% 80%, rgba(6,182,212,0.06) 0%, transparent 60%),
            radial-gradient(ellipse 50% 40% at 50% 50%, rgba(139,92,246,0.04) 0%, transparent 60%) !important;
        min-height: 100vh;
    }

    /* ── Force all text to be light ── */
    p, span, label, li, td, th,
    h1, h2, h3, h4, h5, h6,
    .stSubheader, .stTitle,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li {
        color: var(--text-primary) !important;
    }

    .stMarkdown div, .stMarkdown p {
        color: var(--text-primary) !important;
    }

    /* ── Tabs — modern pill style ── */
    [data-testid="stTabs"] {
        background: var(--bg-card);
        border-radius: var(--radius-lg);
        padding: 6px;
        border: 1px solid var(--border-subtle);
        backdrop-filter: blur(16px);
    }

    button[data-baseweb="tab"] {
        border-radius: var(--radius-md) !important;
        padding: 0.6rem 1.2rem !important;
        transition: var(--transition-smooth) !important;
    }

    button[data-baseweb="tab"] p {
        color: var(--text-muted) !important;
        font-weight: 500 !important;
        font-size: 0.88rem !important;
        letter-spacing: 0.01em !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, var(--accent-indigo), var(--accent-violet)) !important;
        box-shadow: 0 4px 15px rgba(99,102,241,0.3) !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Remove the tab underline indicator */
    [data-testid="stTabs"] [role="tablist"] > div:last-child {
        display: none !important;
    }

    /* ── Hero section ── */
    .aurora-hero {
        position: relative;
        overflow: hidden;
        border-radius: var(--radius-xl);
        padding: 2.5rem 3rem;
        margin-bottom: 2rem;
        background: linear-gradient(135deg,
            rgba(99,102,241,0.12) 0%,
            rgba(139,92,246,0.08) 40%,
            rgba(6,182,212,0.06) 100%);
        border: 1px solid var(--border-subtle);
        backdrop-filter: blur(20px);
        text-align: center;
    }

    .aurora-hero::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: conic-gradient(
            from 0deg at 50% 50%,
            transparent 0deg,
            rgba(99,102,241,0.05) 60deg,
            transparent 120deg,
            rgba(6,182,212,0.04) 180deg,
            transparent 240deg,
            rgba(139,92,246,0.05) 300deg,
            transparent 360deg
        );
        animation: aurora-rotate 20s linear infinite;
    }

    @keyframes aurora-rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }

    .aurora-hero h1 {
        position: relative;
        font-size: 2.6rem;
        font-weight: 800;
        margin: 0 0 0.6rem 0;
        letter-spacing: -0.03em;
        background: linear-gradient(135deg, #818cf8, #a78bfa, #22d3ee, #34d399);
        background-size: 300% 300%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: gradient-shift 6s ease infinite;
    }

    @keyframes gradient-shift {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }

    .aurora-hero p {
        position: relative;
        color: var(--text-secondary) !important;
        font-size: 1.05rem;
        font-weight: 400;
        margin: 0;
        max-width: 540px;
        margin-inline: auto;
        line-height: 1.6;
    }

    /* ── Glass cards ── */
    .glass-card {
        background: var(--bg-card);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-lg);
        padding: 1.4rem 1.6rem;
        backdrop-filter: blur(16px);
        margin-bottom: 1rem;
        transition: var(--transition-smooth);
    }

    .glass-card:hover {
        border-color: var(--border-glow);
        box-shadow: var(--shadow-glow);
    }

    /* ── Starter cards ── */
    .starter-card {
        background: linear-gradient(135deg,
            rgba(99,102,241,0.06) 0%,
            rgba(139,92,246,0.04) 100%);
        border: 1px solid rgba(99,102,241,0.15);
        border-left: 3px solid var(--accent-indigo);
        border-radius: 0 var(--radius-md) var(--radius-md) 0;
        padding: 1.1rem 1.4rem;
        margin: 0.5rem 0;
        color: var(--text-primary) !important;
        font-size: 0.95rem;
        line-height: 1.7;
        transition: var(--transition-smooth);
    }

    .starter-card:hover {
        border-left-color: var(--accent-cyan);
        background: linear-gradient(135deg,
            rgba(99,102,241,0.1) 0%,
            rgba(6,182,212,0.06) 100%);
        transform: translateX(6px);
        box-shadow: 0 4px 20px rgba(99,102,241,0.1);
    }

    .starter-number {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: linear-gradient(135deg, var(--accent-indigo), var(--accent-violet));
        color: white !important;
        font-size: 0.75rem;
        font-weight: 700;
        margin-right: 0.75rem;
        flex-shrink: 0;
    }

    /* ── Theme pills ── */
    .theme-pill {
        display: inline-block;
        background: linear-gradient(135deg, rgba(99,102,241,0.2), rgba(139,92,246,0.15));
        color: #a5b4fc !important;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 0.3rem 0.85rem;
        border-radius: 999px;
        margin: 0.2rem 0.25rem 0.2rem 0;
        letter-spacing: 0.03em;
        border: 1px solid rgba(99,102,241,0.25);
        transition: var(--transition-smooth);
    }

    .theme-pill:hover {
        background: linear-gradient(135deg, rgba(99,102,241,0.35), rgba(139,92,246,0.25));
        border-color: rgba(99,102,241,0.5);
        transform: translateY(-1px);
    }

    /* ── Fact-check result box ── */
    .fact-result {
        background: linear-gradient(135deg,
            rgba(16,185,129,0.06) 0%,
            rgba(6,182,212,0.04) 100%);
        border: 1px solid rgba(16,185,129,0.2);
        border-radius: var(--radius-md);
        padding: 1.3rem 1.5rem;
        color: var(--text-primary) !important;
        font-size: 0.93rem;
        line-height: 1.75;
    }

    .fact-result strong {
        color: var(--accent-emerald) !important;
    }

    /* ── Section labels ── */
    .section-label {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        color: var(--text-secondary) !important;
        font-size: 0.82rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin: 1.6rem 0 0.8rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid var(--border-subtle);
    }

    .section-label .label-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: var(--accent-indigo);
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg,
            rgba(10,14,26,0.97) 0%,
            rgba(17,24,39,0.95) 100%) !important;
        border-right: 1px solid var(--border-subtle) !important;
    }

    section[data-testid="stSidebar"] .stMarkdown h2 {
        font-size: 1.15rem !important;
        font-weight: 700 !important;
        letter-spacing: -0.01em !important;
    }

    /* ── Sidebar profile card ── */
    .profile-header {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 1rem 1.2rem;
        background: var(--bg-card);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-md);
        margin-bottom: 1.2rem;
    }

    .profile-avatar {
        width: 42px;
        height: 42px;
        border-radius: 12px;
        background: linear-gradient(135deg, var(--accent-indigo), var(--accent-cyan));
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
        flex-shrink: 0;
    }

    .profile-info h3 {
        color: var(--text-primary) !important;
        font-size: 0.95rem;
        font-weight: 600;
        margin: 0 !important;
    }

    .profile-info p {
        color: var(--text-muted) !important;
        font-size: 0.78rem;
        margin: 0 !important;
    }

    /* ── Inputs & textareas ── */
    div[data-baseweb="input"] input,
    div[data-baseweb="textarea"] textarea {
        background-color: rgba(17, 24, 39, 0.6) !important;
        color: var(--text-primary) !important;
        border-radius: var(--radius-sm) !important;
        border: 1px solid var(--border-subtle) !important;
        transition: var(--transition-smooth) !important;
        font-family: var(--font-main) !important;
    }

    div[data-baseweb="input"] input:focus,
    div[data-baseweb="textarea"] textarea:focus {
        border-color: var(--accent-indigo) !important;
        box-shadow: 0 0 0 3px rgba(99,102,241,0.15) !important;
    }

    div[data-baseweb="input"] input::placeholder,
    div[data-baseweb="textarea"] textarea::placeholder {
        color: var(--text-muted) !important;
    }

    /* ── Buttons — gradient with glow ── */
    .stButton > button {
        background: linear-gradient(135deg, var(--accent-indigo), var(--accent-violet)) !important;
        color: white !important;
        border: none !important;
        border-radius: var(--radius-sm) !important;
        font-weight: 600 !important;
        font-family: var(--font-main) !important;
        letter-spacing: 0.01em !important;
        transition: var(--transition-smooth) !important;
        padding: 0.55rem 1.6rem !important;
        box-shadow: 0 2px 10px rgba(99,102,241,0.2) !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 30px rgba(99,102,241,0.35) !important;
    }

    .stButton > button:active {
        transform: translateY(0) !important;
    }

    /* ── Status messages ── */
    .msg-success {
        background: rgba(16,185,129,0.08);
        border: 1px solid rgba(16,185,129,0.25);
        border-radius: var(--radius-sm);
        padding: 0.75rem 1rem;
        color: #6ee7b7 !important;
        font-size: 0.88rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .msg-error {
        background: rgba(244,63,94,0.08);
        border: 1px solid rgba(244,63,94,0.25);
        border-radius: var(--radius-sm);
        padding: 0.75rem 1rem;
        color: #fda4af !important;
        font-size: 0.88rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* ── Metrics ── */
    [data-testid="metric-container"] {
        background: var(--bg-card) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: var(--radius-md) !important;
        padding: 1rem !important;
        transition: var(--transition-smooth) !important;
    }

    [data-testid="metric-container"]:hover {
        border-color: var(--border-glow) !important;
    }

    [data-testid="stMetricValue"] {
        color: var(--accent-indigo) !important;
        font-weight: 700 !important;
    }

    /* ── Dividers ── */
    hr {
        border-color: var(--border-subtle) !important;
    }

    /* ── Expanders ── */
    [data-testid="stExpander"] {
        border: 1px solid var(--border-subtle) !important;
        border-radius: var(--radius-md) !important;
        background: var(--bg-card) !important;
        backdrop-filter: blur(12px) !important;
    }

    [data-testid="stExpander"] summary {
        color: var(--text-primary) !important;
    }

    /* ── Footer ── */
    .app-footer {
        text-align: center;
        padding: 2rem 1rem 1rem;
        margin-top: 3rem;
        border-top: 1px solid var(--border-subtle);
    }

    .app-footer p {
        color: var(--text-muted) !important;
        font-size: 0.78rem;
        margin: 0.2rem 0;
    }

    .footer-stack {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.4rem;
        flex-wrap: wrap;
    }

    .footer-chip {
        display: inline-block;
        font-size: 0.7rem;
        font-weight: 500;
        padding: 0.2rem 0.55rem;
        border-radius: 999px;
        background: rgba(99,102,241,0.1);
        color: #818cf8 !important;
        border: 1px solid rgba(99,102,241,0.15);
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb {
        background: rgba(99,102,241,0.3);
        border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(99,102,241,0.5);
    }

    /* ── Responsive tweaks ── */
    @media (max-width: 768px) {
        .aurora-hero { padding: 1.5rem 1.2rem; }
        .aurora-hero h1 { font-size: 1.8rem; }
        .aurora-hero p { font-size: 0.9rem; }
        .starter-card { padding: 0.9rem 1rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Lazy-load services (imported here to avoid errors before sys.path is set)
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner="⚙️ Loading AI models (first run only)…")
def _load_services():
    """Load and cache the ML services — called once per Streamlit session."""
    from app.services.event_analyzer import extract_event_themes
    from app.services.topic_generator import generate_topics
    from app.services.fact_checker import fact_check
    from app.services.feedback_logger import log_feedback, load_feedback
    from app.services.history_logger import log_conversation, load_history
    return {
        "extract_event_themes": extract_event_themes,
        "generate_topics": generate_topics,
        "fact_check": fact_check,
        "log_feedback": log_feedback,
        "load_feedback": load_feedback,
        "log_conversation": log_conversation,
        "load_history": load_history,
    }


svc = _load_services()

# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------
_DEFAULTS = {
    "generated": False,
    "themes": [],
    "starters": [],
    "feedback_given": {},   # {starter_text: 'like'|'dislike'}
    "history_cache": None,
    "feedback_cache": None,
}
for key, val in _DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ---------------------------------------------------------------------------
# Hero banner
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="aurora-hero">
        <h1>🚀 Network Assistant</h1>
        <p>Generate AI-powered conversation starters tailored to your
        professional interests and upcoming networking events.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ===========================================================================
# SIDEBAR — User Profile
# ===========================================================================
with st.sidebar:
    st.markdown(
        """
        <div class="profile-header">
            <div class="profile-avatar">👤</div>
            <div class="profile-info">
                <h3>Your Profile</h3>
                <p>Set up your identity</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    user_name = st.text_input(
        "Full Name",
        placeholder="e.g. Alex Johnson",
        key="user_name_input",
    )

    interests_raw = st.text_area(
        "Professional Interests",
        placeholder="e.g. machine learning, fintech, product design",
        help="Separate interests with commas",
        height=110,
        key="interests_input",
    )
    interests = [i.strip() for i in interests_raw.split(",") if i.strip()]

    st.markdown("---")

    # Session stats
    st.markdown(
        '<div class="section-label">'
        '<span class="label-dot"></span> Session Stats</div>',
        unsafe_allow_html=True,
    )

    col_a, col_b = st.columns(2)
    with col_a:
        st.metric("Starters", len(st.session_state.starters))
    with col_b:
        st.metric("Feedback", len(st.session_state.feedback_given))

    st.markdown("---")

    # Tech stack footer
    st.markdown(
        """
        <div class="app-footer" style="margin-top:1rem; border:none; padding:0;">
            <div class="footer-stack">
                <span class="footer-chip">DistilBERT</span>
                <span class="footer-chip">GPT-2</span>
                <span class="footer-chip">FastAPI</span>
                <span class="footer-chip">Streamlit</span>
            </div>
            <p style="margin-top:0.5rem;">v1.0.0</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ===========================================================================
# MAIN AREA — Tabs
# ===========================================================================
tab_generate, tab_factcheck, tab_history, tab_feedback = st.tabs(
    ["✨ Generate", "🔍 Fact-Check", "📖 History", "📋 Feedback"]
)

# ---------------------------------------------------------------------------
# TAB 1 — Generate conversation starters
# ---------------------------------------------------------------------------
with tab_generate:
    st.markdown(
        '<div class="section-label">'
        '<span class="label-dot"></span> Event Description</div>',
        unsafe_allow_html=True,
    )

    event_description = st.text_area(
        "Describe the networking event",
        placeholder=(
            "e.g. A tech summit bringing together founders and investors "
            "to discuss the future of AI in healthcare and sustainable "
            "finance…"
        ),
        height=150,
        key="event_description_input",
        label_visibility="collapsed",
    )

    generate_btn = st.button(
        "🚀  Generate Conversation Starters",
        use_container_width=True,
    )

    if generate_btn:
        # Input validation
        if not user_name.strip():
            st.markdown(
                '<div class="msg-error">⚠️ Please enter your name in '
                "the sidebar.</div>",
                unsafe_allow_html=True,
            )
        elif not interests:
            st.markdown(
                '<div class="msg-error">⚠️ Please add at least one '
                "professional interest in the sidebar.</div>",
                unsafe_allow_html=True,
            )
        elif len(event_description.strip()) < 10:
            st.markdown(
                '<div class="msg-error">⚠️ Please provide a more '
                "detailed event description (min 10 characters).</div>",
                unsafe_allow_html=True,
            )
        else:
            try:
                with st.spinner("🤖 Analysing event themes with DistilBERT…"):
                    themes = svc["extract_event_themes"](
                        event_description.strip()
                    )

                with st.spinner("✍️ Generating conversation starters with GPT-2…"):
                    starters = svc["generate_topics"](themes, interests)

                # Persist to history
                svc["log_conversation"]({
                    "user_name": user_name.strip(),
                    "event_description": event_description.strip(),
                    "themes": themes,
                    "starters": starters,
                })

                st.session_state.generated = True
                st.session_state.themes = themes
                st.session_state.starters = starters
                st.session_state.feedback_given = {}
                st.session_state.history_cache = None  # invalidate cache
                st.markdown(
                    '<div class="msg-success">✅ Conversation starters '
                    "generated successfully!</div>",
                    unsafe_allow_html=True,
                )
            except Exception as exc:
                st.error(f"❌ Error generating starters: {exc}")

    # ── Results display ──
    if st.session_state.generated and st.session_state.starters:
        st.markdown(
            '<div class="section-label">'
            '<span class="label-dot"></span> Detected Themes</div>',
            unsafe_allow_html=True,
        )
        pills_html = "".join(
            f'<span class="theme-pill">{t}</span>'
            for t in st.session_state.themes
        )
        st.markdown(
            f'<div class="glass-card">{pills_html}</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="section-label">'
            '<span class="label-dot"></span> Conversation Starters</div>',
            unsafe_allow_html=True,
        )

        for idx, starter in enumerate(st.session_state.starters):
            with st.container():
                st.markdown(
                    f'<div class="starter-card">'
                    f'<span class="starter-number">{idx + 1}</span>'
                    f"{starter}</div>",
                    unsafe_allow_html=True,
                )
                col_like, col_dislike, _ = st.columns([1, 1, 4])

                fb_status = st.session_state.feedback_given.get(starter)

                with col_like:
                    liked = fb_status == "like"
                    if st.button(
                        "👍 Like" if not liked else "✅ Liked",
                        key=f"like_{idx}",
                        disabled=fb_status is not None,
                    ):
                        try:
                            svc["log_feedback"](starter, "like")
                            st.session_state.feedback_given[starter] = "like"
                            st.session_state.feedback_cache = None
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Failed to save feedback: {exc}")

                with col_dislike:
                    disliked = fb_status == "dislike"
                    if st.button(
                        "👎 Dislike" if not disliked else "❌ Disliked",
                        key=f"dislike_{idx}",
                        disabled=fb_status is not None,
                    ):
                        try:
                            svc["log_feedback"](starter, "dislike")
                            st.session_state.feedback_given[starter] = "dislike"
                            st.session_state.feedback_cache = None
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Failed to save feedback: {exc}")

        st.markdown("---")
        st.caption(
            "💾 This session has been automatically saved to your "
            "conversation history."
        )

# ---------------------------------------------------------------------------
# TAB 2 — Fact-Check
# ---------------------------------------------------------------------------
with tab_factcheck:
    st.markdown(
        '<div class="section-label">'
        '<span class="label-dot"></span> Wikipedia Fact-Check</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='color:var(--text-secondary);font-size:0.9rem;"
        "margin-bottom:1rem;'>"
        "Enter any topic, technology, or concept to fetch its Wikipedia "
        "summary in real time.</p>",
        unsafe_allow_html=True,
    )

    fc_query = st.text_input(
        "Query",
        placeholder="e.g. Large Language Models, Blockchain, DistilBERT…",
        key="fact_check_query",
        label_visibility="collapsed",
    )
    fc_btn = st.button(
        "🔎  Look Up on Wikipedia",
        key="fact_check_btn",
        use_container_width=True,
    )

    if fc_btn and fc_query.strip():
        with st.spinner("Fetching Wikipedia summary…"):
            try:
                result = svc["fact_check"](fc_query.strip())
                st.markdown(
                    f'<div class="fact-result">'
                    f"<strong>📖 {fc_query.strip()}</strong>"
                    f"<br><br>{result}</div>",
                    unsafe_allow_html=True,
                )
            except Exception as exc:
                st.error(f"Fact-check failed: {exc}")
    elif fc_btn:
        st.warning("Please enter a query first.")

# ---------------------------------------------------------------------------
# TAB 3 — Conversation History
# ---------------------------------------------------------------------------
with tab_history:
    st.markdown(
        '<div class="section-label">'
        '<span class="label-dot"></span> Previous Conversations</div>',
        unsafe_allow_html=True,
    )

    refresh_history = st.button("🔄  Refresh History", key="refresh_history")

    if refresh_history or st.session_state.history_cache is None:
        try:
            st.session_state.history_cache = svc["load_history"]() or []
        except Exception:
            st.session_state.history_cache = []

    history = st.session_state.history_cache or []

    if not history:
        st.info("No conversation history yet. Generate some starters first!")
    else:
        st.markdown(
            f"<p style='color:var(--text-muted);font-size:0.82rem;'>"
            f"{len(history)} session(s) on record.</p>",
            unsafe_allow_html=True,
        )
        for i, entry in enumerate(reversed(history), 1):
            ts = entry.get("timestamp", "Unknown time")
            name = entry.get("user_name", "Unknown user")
            themes = entry.get("themes", [])
            starters = entry.get("starters", [])
            desc_preview = entry.get("event_description", "")[:80]

            with st.expander(
                f"Session {len(history) - i + 1} — {name} · {ts[:10]}"
            ):
                st.markdown(f"**👤 User:** {name}")
                st.markdown(f"**🕒 Time:** {ts}")
                st.markdown(
                    f"**📝 Event:** {desc_preview}"
                    f"{'…' if len(entry.get('event_description', '')) > 80 else ''}"
                )
                pills = "".join(
                    f'<span class="theme-pill">{t}</span>' for t in themes
                )
                st.markdown(
                    f"**🏷️ Themes:** {pills}", unsafe_allow_html=True
                )
                st.markdown("**💬 Starters:**")
                for s in starters:
                    st.markdown(f"- {s}")

# ---------------------------------------------------------------------------
# TAB 4 — Feedback History
# ---------------------------------------------------------------------------
with tab_feedback:
    st.markdown(
        '<div class="section-label">'
        '<span class="label-dot"></span> Feedback Log</div>',
        unsafe_allow_html=True,
    )

    refresh_fb = st.button(
        "🔄  Refresh Feedback Log", key="refresh_feedback"
    )

    if refresh_fb or st.session_state.feedback_cache is None:
        try:
            st.session_state.feedback_cache = svc["load_feedback"]() or []
        except Exception:
            st.session_state.feedback_cache = []

    feedback = st.session_state.feedback_cache or []

    if not feedback:
        st.info(
            "No feedback recorded yet. Rate some conversation starters first!"
        )
    else:
        # Summary metrics
        likes = sum(1 for f in feedback if f.get("action") == "like")
        dislikes = len(feedback) - likes

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Feedback", len(feedback))
        m2.metric("👍 Likes", likes)
        m3.metric("👎 Dislikes", dislikes)

        st.markdown("---")

        for entry in reversed(feedback):
            action_icon = "👍" if entry.get("action") == "like" else "👎"
            ts = entry.get("timestamp", "")[:16].replace("T", " ")
            suggestion = entry.get("suggestion", "")
            with st.container():
                st.markdown(
                    f'<div class="glass-card">'
                    f'<span style="font-size:1.15rem">{action_icon}</span> '
                    f'<span style="color:#818cf8;font-size:0.75rem;'
                    f'font-weight:500">{ts}</span><br>'
                    f'<span style="color:var(--text-primary);'
                    f'font-size:0.92rem;line-height:1.6">{suggestion}'
                    f"</span></div>",
                    unsafe_allow_html=True,
                )

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="app-footer">
        <div class="footer-stack" style="margin-bottom:0.4rem;">
            <span class="footer-chip">DistilBERT</span>
            <span class="footer-chip">GPT-2</span>
            <span class="footer-chip">Wikipedia API</span>
            <span class="footer-chip">FastAPI</span>
            <span class="footer-chip">Streamlit</span>
        </div>
        <p>Built with ❤️ by GeethaPranathi &middot;
        Personalized Network Assistant v1.0.0</p>
    </div>
    """,
    unsafe_allow_html=True,
)
