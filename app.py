import streamlit as st
import time
import os
from helper import call_backend , speech_to_text, text_to_speech


st.set_page_config(
    page_title="Voice-Based E-Commerce Support Agent",
    page_icon="🎧",
    layout="centered"
)

st.title("🎧 E-Commerce Voice Support Agent")
st.caption("AI-powered customer support for policies & product insights")
st.divider()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


if "voice_text" not in st.session_state:
    st.session_state.voice_text = ""

st.subheader("User Query")

input_mode = st.radio(
    "Choose input mode",
    ["Text", "Voice"],
    horizontal=True
)

user_query = ""

if input_mode == "Text":
    user_query = st.text_input(
        "Type your question here",
        placeholder="e.g. What is the return policy for defective products?"
    )
else:
    st.markdown("🎤 **Record your question**")

    audio_file = st.audio_input("Click to record")

    if audio_file is not None:
        audio_bytes = audio_file.read()

        with st.spinner("Transcribing speech..."):
            text = speech_to_text(audio_bytes)

        if text:
            st.session_state.voice_text = text
            st.success("Transcription successful!")
        else:
            st.error("Could not transcribe audio")

    if st.session_state.voice_text:
        st.markdown("**📝 Query that will be sent to backend:**")
        st.code(st.session_state.voice_text)
        user_query = st.session_state.voice_text

submit = st.button("Submit Query", use_container_width=True)

if submit and user_query.strip():
    with st.spinner("Thinking..."):
        start_time = time.time()
        response = call_backend(user_query)
        latency = round(time.time() - start_time, 2)

    st.session_state.chat_history.append({
        "query": user_query,
        "answer": response.get("answer"),
        "sources": response.get("sources"),
        "latency": latency
    })

st.divider()
st.subheader("Conversation")

if not st.session_state.chat_history:
    st.write("No conversations yet.")
else:
    for item in reversed(st.session_state.chat_history):
        st.markdown(f"**🧑 User:** {item['query']}")
        st.markdown(f"**🤖 Assistant:** {item['answer']}")

        audio_path = text_to_speech(item["answer"])
        audio_file = open(audio_path, "rb")
        audio_bytes = audio_file.read()

        st.audio(audio_bytes, format="audio/mp3")

        audio_file.close()
        os.remove(audio_path)

        st.caption(f"⏱️ {item['latency']}s")

        if item.get("sources"):
            with st.expander("📚 Sources used"):
                for i, src in enumerate(item["sources"], start=1):
                    meta = src.get("metadata", {})
                    page = meta.get("page", "N/A")
                    chunk = meta.get("chunk_id", "N/A")
                    source_file = meta.get("source", "Unknown")

                    st.markdown(
                        f"**Source {i}:**  \n"
                        f"- 📄 File: `{source_file}`  \n"
                        f"- 📑 Page: {page}  \n"
                        f"- 🔖 Chunk: `{chunk}`"
                    )

        st.divider()