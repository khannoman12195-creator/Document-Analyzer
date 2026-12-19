```python
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from vectorstore import search, get_vectorstore


# =====================================================
# PHASE 1: API KEY AND LLM SETUP
# =====================================================

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    groq_api_key=groq_api_key,
    temperature=0
)


# =====================================================
# PHASE 2: Q&A CHAIN
# =====================================================

prompt = ChatPromptTemplate.from_template("""
You are a document assistant.
Answer the question using ONLY the context below.
If the answer is not in the context, say:
"I could not find this in the uploaded documents."

Do not use any outside knowledge.

Context:
{context}

Question: {question}
Answer:
""")

qa_chain = prompt | llm | StrOutputParser()


def format_context(docs):
    parts = []

    for d in docs:
        page = d.metadata.get("page")
        label = d.metadata.get("file", "unknown")

        if page is not None:
            label += f", page {page + 1}"

        parts.append(f"[{label}]\n{d.page_content}")

    return "\n\n".join(parts)


def answer_question(question, k=4):
    docs = search(question, k=k)

    if not docs:
        return {
            "answer": "No documents uploaded yet.",
            "sources": []
        }

    answer = qa_chain.invoke({
        "context": format_context(docs),
        "question": question
    })

    sources = []

    for d in docs:
        page = d.metadata.get("page")
        sources.append((
            d.metadata.get("file"),
            page + 1 if page is not None else None
        ))

    return {
        "answer": answer,
        "sources": sources
    }


# =====================================================
# PHASE 3: TOOLS
# =====================================================

@tool
def list_documents() -> str:
    """List the names of all uploaded documents."""

    data = get_vectorstore().get(include=["metadatas"])

    names = sorted({
        m.get("file")
        for m in data["metadatas"]
        if m.get("file")
    })

    return ", ".join(names) if names else "No documents uploaded yet."


@tool
def search_documents(query: str) -> str:
    """Search uploaded documents for specific information."""

    docs = search(query, k=4)

    if not docs:
        return "No relevant content found."

    return format_context(docs)


@tool
def summarize_document(file_name: str) -> str:
    """Summarize one document using its exact file name."""

    data = get_vectorstore().get(
        where={"file": file_name},
        include=["documents"]
    )

    if not data["ids"]:
        return f"Document '{file_name}' not found."

    pairs = sorted(
        zip(data["ids"], data["documents"]),
        key=lambda p: int(p[0].split("_")[-1])
    )

    document_text = "\n".join(
        doc for _, doc in pairs
    )[:12000]

    response = llm.invoke(
        "Summarize the following document in 5 short bullet points:\n\n"
        + document_text
    )

    return response.content


# =====================================================
# PHASE 4: AI AGENT WITH MEMORY
# =====================================================

SYSTEM_PROMPT = """
You are a document assistant.
Answer only from the uploaded documents.

Use search_documents for questions about content.
Use summarize_document for summaries.
Use list_documents to see available files.

If the answer is not in the documents, say so.
Mention the file name in your answer.

Use conversation history to understand follow-up questions.

When searching for follow-up questions, write a complete query.

If the user says 'this file' or 'this document',
call list_documents first.

If exactly one document exists, use it.
If several documents exist, ask which one they mean.

For questions like 'what is in this file',
use summarize_document.
"""


agent = create_agent(
    model=llm,
    tools=[
        list_documents,
        search_documents,
        summarize_document
    ],
    system_prompt=SYSTEM_PROMPT,
    checkpointer=InMemorySaver()
)


def ask_agent(question, thread_id="default"):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        },
        config=config
    )

    return result["messages"][-1].content


# =====================================================
# PHASE 5: TEST
# =====================================================

if __name__ == "__main__":

    print("--- User 1 ---")

    for q in [
        "What is the minimum attendance required?",
        "And what is the late fine for library books?",
        "What was my first question?"
    ]:

        print("Q:", q)
        print("A:", ask_agent(q, thread_id="user1"))
        print("-" * 40)

    print("--- User 2 (New Thread) ---")

    q = "What was my first question?"

    print("Q:", q)
    print("A:", ask_agent(q, thread_id="user2"))
```