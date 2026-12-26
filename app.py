"""Run with: streamlit run app.py"""
import streamlit as st
from config import ROOT
from embeddings import Embedder
from ingestion import ingest
from retriever import VectorStore
from rag import answer_question, GENERAL_LEAVE

st.set_page_config(page_title="Campus FAQ", page_icon="📚", layout="wide")

@st.cache_resource(show_spinner="Building knowledge base…")
def get_store(mode, engine):
    chunks, manifest = ingest()
    if any(row["extraction_status"] != "extracted" for row in manifest):
        raise RuntimeError("One or more documents could not be extracted.")
    return VectorStore(chunks, Embedder(mode), engine), manifest

st.title("Campus FAQ")
st.caption("Cedar Valley College · Fictional library, examination and student handbook")
with st.sidebar:
    st.header("Retrieval settings")
    mode_label = st.radio("Embedding", ["Semantic (MiniLM)", "Offline (word hashing)"])
    mode = "semantic" if mode_label.startswith("Semantic") else "offline"
    engine_label = st.radio("Vector search", ["FAISS", "NumPy (offline fallback)"])
    engine = "faiss" if engine_label == "FAISS" else "numpy"
    model = st.text_input("Optional local Ollama model", placeholder="e.g. llama3.2")
    st.caption("Leave blank for verbatim, cited answers. Generated answers require a running local Ollama server.")
try:
    store, manifest = get_store(mode, engine)
except Exception as exc:
    st.error(f"Index initialization failed: {exc}")
    st.info("Install requirements and download the MiniLM model, or select the explicit offline / NumPy options.")
    st.stop()

tabs = st.tabs(["Ask the knowledge base", "Leave comparison", "Document manifest", "Vector metadata"])
with tabs[0]:
    with st.form("ask"):
        query = st.text_input("Your question", placeholder="How many books may I borrow?")
        submit = st.form_submit_button("Ask", type="primary")
    if submit:
        result = answer_question(query, store, model.strip() or None)
        st.write(result["answer"])
        st.caption("Answer mode: " + result["mode"])
        for source in result["sources"]:
            st.markdown(f"**Source:** {source['filename']} · page {source['page']}")
            st.write(source["evidence"])
        with st.expander("Retrieved chunks and cosine scores"):
            st.json(result["retrieved"])
with tabs[1]:
    st.subheader("Question: How many days of personal leave can students take per semester?")
    left, right = st.columns(2)
    left.markdown("**General answer (no retrieval)**")
    left.write(GENERAL_LEAVE)
    right.markdown("**Grounded handbook answer**")
    result = answer_question("How many days of personal leave can students take per semester?", store)
    right.write(result["answer"])
    right.caption("Exact fictional policy from the handbook; general text is illustrative, not an institution's policy.")
with tabs[2]:
    st.dataframe(manifest, width="stretch")
with tabs[3]:
    st.write(f"{len(store.chunks)} chunks · {store.vectors.shape[1]} vector dimensions · {engine}")
    st.dataframe([c.to_dict() for c in store.chunks], width="stretch")
