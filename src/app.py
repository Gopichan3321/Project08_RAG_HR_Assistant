"""
app.py - Streamlit chat UI for the HR policy assistant.

  pip install streamlit
  streamlit run src/app.py
"""
import sys
from pathlib import Path
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
import config
from rag import RAGPipeline

st.set_page_config(page_title="HR Policy Assistant", page_icon="📘")


@st.cache_resource
def load_bot():
    return RAGPipeline()


bot = load_bot()
with st.sidebar:
    st.header("📘 HR Policy Assistant")
    st.caption(f"Mode: **{bot.gen.name}**")
    if config.DEMO_MODE:
        st.info("Demo mode: answers are extracted sentences. Add your Claude API key in src/config.py for full answers.")
    st.write("**Knowledge base**")
    for d in sorted({c.doc for c in bot.chunks}):
        st.write("•", d.split("_", 1)[1].replace("_", " "))
    st.write("**Try:**")
    examples = ["How many sick leaves do I get?", "What is the hotel limit in Pune?", "And in Nagpur?",
                "Can I install Zoom on my laptop?", "What is the dress code?"]
    for e in examples:
        if st.button(e, use_container_width=True):
            st.session_state.pending = e
    if st.button("Clear chat"):
        st.session_state.messages = []

st.session_state.setdefault("messages", [])
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

q = st.chat_input("Ask about leave, travel, hybrid work, benefits ...") or st.session_state.pop("pending", None)
if q:
    st.session_state.messages.append({"role": "user", "content": q})
    with st.chat_message("user"):
        st.markdown(q)
    history = st.session_state.messages[:-1]
    res = bot.ask(q, [{"role": m["role"], "content": m["content"]} for m in history])
    with st.chat_message("assistant"):
        st.markdown(res["answer"])
        if res["standalone_question"] != q:
            st.caption(f"Understood as: {res['standalone_question']}")
        if res["citations"]:
            with st.expander(f"Sources ({len(res['citations'])}) · confidence {res['confidence']}"):
                for c in res["citations"]:
                    st.markdown(f"**{c['doc']} › {c['section']}**  \n{c['snippet']}…")
    st.session_state.messages.append({"role": "assistant", "content": res["answer"]})
