import os
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader

# file extension -> kaunsa loader
SUPPORTED = {
    ".pdf": PyPDFLoader,
    ".docx": Docx2txtLoader,
    ".txt": TextLoader,
}


def load_document(file_path):
    # 1. File sach me hai ya nahi
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    # 2. Extension nikalo (.PDF ho ya .pdf, dono chalen)
    ext = os.path.splitext(file_path)[1].lower()

    # 3. Unsupported type pe saaf error
    if ext not in SUPPORTED:
        raise ValueError(f"Unsupported file type '{ext}'. Supported: {list(SUPPORTED)}")

    # 4. Sahi loader chuno
    loader_class = SUPPORTED[ext]
    if ext == ".txt":
        loader = loader_class(file_path, encoding="utf-8")
    else:
        loader = loader_class(file_path)

    # 5. Load karo
    docs = loader.load()

    # 6. Text khali hai? (scanned PDF ka case)
    if not any(d.page_content.strip() for d in docs):
        raise ValueError(f"No text found in '{os.path.basename(file_path)}'. It may be a scanned file.")

    # 7. Har part me file ka naam jodo
    file_name = os.path.basename(file_path)
    for d in docs:
        d.metadata["file"] = file_name

    return docs


if __name__ == "__main__":
    for path in ["uploads/test.pdf", "uploads/test.docx", "uploads/test.txt", "uploads/test.csv", "uploads/missing.txt"]:
        try:
            docs = load_document(path)
            print(f"OK   {path}: {len(docs)} part(s) | metadata: {docs[0].metadata}")
            print("     text:", docs[0].page_content[:60].replace("\n", " "))
        except Exception as e:
            print(f"FAIL {path}: {type(e).__name__}: {e}")












