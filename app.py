"""
app.py  –  AI Document Search Engine (powered by PageIndex.ai)
Run with:  streamlit run app.py
"""

import os
import time
import tempfile
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PageIndex · AI Document Search",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Mono', monospace; }

[data-testid="stSidebar"] { background: #0f0f11; border-right: 1px solid #222; }
[data-testid="stSidebar"] * { color: #e0e0e0 !important; }

.main .block-container { background: #f5f3ee; max-width: 1100px; padding-top: 2rem; }

.brand-header { display: flex; align-items: baseline; gap: 10px; margin-bottom: 0.2rem; }
.brand-title  { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 2.6rem; color: #0f0f11; letter-spacing: -1px; }
.brand-tag    { font-family: 'DM Mono', monospace; font-size: 0.75rem; color: #888; text-transform: uppercase; letter-spacing: 2px; }

.doc-card {
    background: #252525; border: 1px solid #ddd; border-left: 4px solid #0f0f11;
    border-radius: 4px; padding: 0.9rem 1.1rem; margin-bottom: 0.7rem;
}
.doc-name  { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.9rem; color: #0f0f11; }
.doc-meta  { font-size: 0.72rem; color: #888; margin-top: 3px; }
.doc-status-completed { color: #2e7d32; font-weight: 600; }
.doc-status-processing { color: #e65100; font-weight: 600; }
.doc-status-failed    { color: #c62828; font-weight: 600; }

.answer-box {
    background: #fff; border: 1px solid #ddd; border-left: 4px solid #0f0f11;
    border-radius: 4px; padding: 1.3rem 1.5rem; margin-top: 1rem;
    font-size: 0.9rem; line-height: 1.75; color: #222;
}

.stat-box { background: #0f0f11; border-radius: 6px; padding: 1rem 1.2rem; text-align: center; margin-bottom: 0.8rem; }
.stat-num  { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 2rem; color: #fff; line-height: 1; }
.stat-label { font-size: 0.68rem; color: #888; text-transform: uppercase; letter-spacing: 1.5px; margin-top: 4px; }

.chat-user      { background: #1b1b1b; color: #fff; border-radius: 6px; padding: 0.7rem 1rem; margin: 0.5rem 0; font-size: 0.85rem; }
.chat-assistant { background: #242424; border: 1px solid #ddd; border-radius: 6px; padding: 0.7rem 1rem; margin: 0.5rem 0; font-size: 0.85rem; line-height: 1.7; color: #fff; }

[data-testid="stTextInput"] input {
    font-family: 'DM Mono', monospace !important; font-size: 0.95rem !important;
    border-radius: 2px !important; border: 2px solid #0f0f11 !important;
    background: #252525 !important; color: #fff !important;
}
div[data-testid="stButton"] button {
    background: #0f0f11; color: #fff; border: none; border-radius: 2px;
    font-family: 'Syne', sans-serif; font-weight: 700; letter-spacing: 1px;
}
div[data-testid="stButton"] button:hover { background: #333; }
</style>
""", unsafe_allow_html=True)

# ── PageIndex client ──────────────────────────────────────────────────────────
from pageindex import PageIndexClient
from utils.search_graph import make_graph, run_search

api_key = os.getenv("PAGEINDEX_API_KEY", "")

@st.cache_resource
def get_client(key: str) -> PageIndexClient:
    return PageIndexClient(api_key=key)

@st.cache_resource
def get_graph(_client):
    return make_graph(_client)

# ── Helpers ───────────────────────────────────────────────────────────────────

def fetch_documents(client: PageIndexClient) -> list[dict]:
    """Return list of all documents from PageIndex cloud."""
    try:
        result = client.list_documents(limit=100)
        return result.get("documents", [])
    except Exception as e:
        st.error(f"Failed to fetch documents: {e}")
        return []

def status_class(status: str) -> str:
    return {
        "completed":  "doc-status-completed",
        "processing": "doc-status-processing",
        "failed":     "doc-status-failed",
    }.get(status, "doc-status-processing")

# ── API key gate ──────────────────────────────────────────────────────────────
if not api_key:
    st.markdown("""
    <div class="brand-header">
        <span class="brand-title">PageIndex</span>
        <span class="brand-tag">AI Document Search</span>
    </div>
    """, unsafe_allow_html=True)
    st.warning("⚠️ No API key found. Set `PAGEINDEX_API_KEY` in your `.env` file or environment.")
    st.code("PAGEINDEX_API_KEY=your_key_here", language="bash")
    st.markdown("Get your key at [dash.pageindex.ai/api-keys](https://dash.pageindex.ai/api-keys)")
    st.stop()

pi_client = get_client(api_key)
graph     = get_graph(pi_client)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📄 PageIndex")
    st.markdown("---")

    docs = fetch_documents(pi_client)
    completed_docs = [d for d in docs if d.get("status") == "completed"]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f'<div class="stat-box"><div class="stat-num">{len(docs)}</div><div class="stat-label">Documents</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="stat-box"><div class="stat-num">{len(completed_docs)}</div><div class="stat-label">Ready</div></div>', unsafe_allow_html=True)

    st.markdown("### Documents")
    if docs:
        for d in docs:
            sc = status_class(d.get("status", ""))
            pages = d.get("pageNum", "—")
            st.markdown(f"""
            <div class="doc-card">
                <div class="doc-name">📄 {d['name']}</div>
                <div class="doc-meta">
                    <span class="{sc}">{d.get('status','—').upper()}</span>
                    &nbsp;·&nbsp; {pages} pages
                </div>
            </div>""", unsafe_allow_html=True)
    else:
        st.caption("No documents yet. Upload one →")

    st.markdown("---")
    st.markdown("### ⚙️ Search Scope")
    doc_options = {"All Documents": None}
    doc_options.update({d["name"]: d["id"] for d in completed_docs})
    selected_label = st.selectbox("Search within", list(doc_options.keys()))
    selected_doc_id = doc_options[selected_label]

# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="brand-header">
    <span class="brand-title">PageIndex</span>
    <span class="brand-tag">AI Document Search</span>
</div>
<p style="color:#666;font-size:0.85rem;margin-top:0;">
    Upload PDFs → PageIndex cloud builds a hierarchical tree index → ask questions in natural language.
</p>
""", unsafe_allow_html=True)
st.markdown("---")

tab_search, tab_chat, tab_upload, tab_manage = st.tabs([
    "🔍 Search", "💬 Chat", "📤 Upload", "🗂️ Manage"
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB: SEARCH (single Q&A)
# ══════════════════════════════════════════════════════════════════════════════
with tab_search:
    st.markdown("#### Ask a question about your documents")

    query = st.text_input("Query", placeholder="e.g. What are the key findings?", label_visibility="collapsed")

    col_btn, col_hint = st.columns([1, 5])
    with col_btn:
        search_clicked = st.button("Search →", use_container_width=True)
    with col_hint:
        if selected_doc_id:
            st.caption(f"Searching within: **{selected_label}**")
        else:
            st.caption(f"Searching across **all {len(completed_docs)} ready document(s)**")

    if search_clicked and query:
        if not completed_docs:
            st.warning("No completed documents found. Upload and wait for processing first.")
        else:
            with st.spinner("Searching with PageIndex…"):
                doc_ids = [selected_doc_id] if selected_doc_id else None
                state = run_search(graph, query=query, doc_ids=doc_ids)

            if state.get("status") == "error":
                st.error(state.get("error", "Unknown error."))
            else:
                st.markdown(f'<div class="answer-box">{state["answer"]}</div>', unsafe_allow_html=True)

    elif search_clicked and not query:
        st.warning("Please enter a query.")

    if not completed_docs:
        st.markdown("""
        <div style="margin-top:2rem;padding:1.5rem;border:2px dashed #ccc;border-radius:6px;text-align:center;color:#888;">
            📭 No ready documents.<br><small>Head to <strong>Upload</strong> tab to get started.</small>
        </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB: CHAT (multi-turn conversation)
# ══════════════════════════════════════════════════════════════════════════════
with tab_chat:
    st.markdown("#### Multi-turn chat with your documents")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # ── Input stays fixed at top ──────────────────────────────────────────────
    chat_query = st.text_input("Message", placeholder="Ask a follow-up question…", label_visibility="collapsed", key="chat_input")

    col_send, col_clear = st.columns([1, 1])
    with col_send:
        send_clicked = st.button("Send →", use_container_width=True)
    with col_clear:
        if st.button("Clear chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

    # ── Handle send ───────────────────────────────────────────────────────────
    if send_clicked and chat_query:
        if not completed_docs:
            st.warning("No completed documents found.")
        else:
            with st.spinner("Thinking…"):
                doc_ids = [selected_doc_id] if selected_doc_id else None
                state = run_search(
                    graph,
                    query=chat_query,
                    doc_ids=doc_ids,
                    chat_history=st.session_state.chat_history,
                )
            if state.get("status") == "error":
                st.error(state.get("error"))
            else:
                st.session_state.chat_history.append({"role": "user",      "content": chat_query})
                st.session_state.chat_history.append({"role": "assistant", "content": state["answer"]})
                st.rerun()

    # ── Messages stack below input, newest first ──────────────────────────────
    for msg in reversed(st.session_state.chat_history):
        css_class = "chat-user" if msg["role"] == "user" else "chat-assistant"
        icon = "🧑" if msg["role"] == "user" else "🤖"
        st.markdown(f'<div class="{css_class}">{icon} {msg["content"]}</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB: UPLOAD
# ══════════════════════════════════════════════════════════════════════════════
with tab_upload:
    st.markdown("#### Upload PDFs to PageIndex cloud")
    st.caption("PageIndex processes your PDF into a hierarchical tree index. Processing usually takes 30–120 seconds.")

    uploaded_files = st.file_uploader(
        "Drop PDF files here", type=["pdf"],
        accept_multiple_files=True, label_visibility="collapsed",
    )

    if uploaded_files:
        if st.button("📥 Upload & index", use_container_width=False):
            progress = st.progress(0, text="Starting…")
            summary = []

            existing_names = {d["name"] for d in docs}

            for fi, uf in enumerate(uploaded_files):
                progress.progress(fi / len(uploaded_files), text=f"Uploading {uf.name}…")

                if uf.name in existing_names:
                    summary.append(f"⏩ **{uf.name}** – already exists in PageIndex, skipped.")
                    continue

                try:
                    # Write to temp file (PageIndex SDK needs a file path)
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                        tmp.write(uf.read())
                        tmp_path = tmp.name

                    result = pi_client.submit_document(tmp_path)
                    os.unlink(tmp_path)

                    doc_id = result.get("doc_id", "—")
                    summary.append(f"✅ **{uf.name}** – submitted (doc_id: `{doc_id}`). Processing in cloud…")

                except Exception as e:
                    summary.append(f"❌ **{uf.name}** – error: {e}")

            progress.progress(1.0, text="Done!")
            for line in summary:
                st.markdown(line)

            st.info("⏳ PageIndex is processing your documents in the cloud. Refresh the page in ~60s to see them as 'Completed'.")
            st.cache_resource.clear()

# ══════════════════════════════════════════════════════════════════════════════
# TAB: MANAGE
# ══════════════════════════════════════════════════════════════════════════════
with tab_manage:
    st.markdown("#### Manage documents in PageIndex cloud")

    if st.button("🔄 Refresh document list"):
        st.cache_resource.clear()
        st.rerun()

    if not docs:
        st.info("No documents found.")
    else:
        for d in docs:
            sc    = status_class(d.get("status", ""))
            pages = d.get("pageNum", "—")
            col_info, col_del = st.columns([6, 1])
            with col_info:
                st.markdown(f"""
                <div class="doc-card">
                    <div class="doc-name">📄 {d['name']}</div>
                    <div class="doc-meta">
                        <span class="{sc}">{d.get('status','—').upper()}</span>
                        &nbsp;·&nbsp; {pages} pages
                        &nbsp;·&nbsp; ID: <code>{d['id']}</code>
                    </div>
                </div>""", unsafe_allow_html=True)
            with col_del:
                st.markdown("<div style='margin-top:12px'></div>", unsafe_allow_html=True)
                if st.button("🗑️", key=f"del_{d['id']}", help=f"Delete {d['name']}"):
                    try:
                        pi_client.delete_document(d["id"])
                        st.success(f"Deleted {d['name']}")
                        st.cache_resource.clear()
                        st.rerun()
                    except Exception as e:
                        st.error(f"Delete failed: {e}")