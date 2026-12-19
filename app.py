import os
import uuid
import streamlit as st

# Hamesha isi folder me kaam karo (taaki uploads aur chroma_db sahi jagah milen)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

print(f"base: {BASE_DIR}")

from vectorstore import ingest_file, get_vectorstore
from agent import ask_agent

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

st.set_page_config(page_title="Document Analyzer", page_icon="📄")
st.title("📄 AI Document Analyzer")

# ---------- Session state: har browser session ki apni memory ----------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
if "processed" not in st.session_state:
    st.session_state.processed = set()

# ---------- Sidebar: upload ----------
with st.sidebar:
    st.header("Upload documents")
    files = st.file_uploader(
        "PDF, DOCX",
        type=["pdf", "docx"],
        accept_multiple_files=True,
    )

    for f in files or []:
        key = (f.name, f.size)
        if key in st.session_state.processed:
            continue

        save_path = os.path.join(UPLOAD_DIR, f.name)
        with open(save_path, "wb") as out:
            out.write(f.getbuffer())

        try:
            with st.spinner(f"Processing {f.name}..."):
                n = ingest_file(save_path)
            st.session_state.processed.add(key)
            st.success(f"{f.name}: ready" if n else f"{f.name}: already stored")
        except Exception as e:
            st.error(f"{f.name}: {e}")

    st.divider()
    st.subheader("Stored documents")
    data = get_vectorstore().get(include=["metadatas"])
    names = sorted({m.get("file") for m in data["metadatas"] if m.get("file")})
    if names:
        for n in names:
            st.write("•", n)
    else:
        st.caption("No documents yet")

    if st.button("New chat"):
        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.rerun()

# ---------- Chat history dikhao ----------
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# ---------- Naya sawal ----------
question = st.chat_input("Ask about your documents...")

if question:
    print("Ques block now executing....")
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer = ask_agent(question, thread_id=st.session_state.thread_id)
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})