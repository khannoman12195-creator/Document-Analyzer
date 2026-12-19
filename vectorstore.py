# from functools import lru_cache
# import os
# import hashlib
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_chroma import Chroma
# from loaders import load_document

# DB_DIR = "chroma_db"
# @lru_cache(maxsize=1)



# def get_embeddings():
#     from langchain_huggingface import HuggingFaceEmbeddings
#     return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


# def get_vectorstore(embeddings=None):
#     embeddings = embeddings or get_embeddings()
#     return Chroma(
#         collection_name="documents",
#         embedding_function=embeddings,
#         persist_directory=DB_DIR,
#     )


# def file_hash(file_path):
#     sha = hashlib.sha256()
#     with open(file_path, "rb") as f:
#         sha.update(f.read())
#     return sha.hexdigest()[:16]


# def ingest_file(file_path, embeddings=None):
#     vs = get_vectorstore(embeddings)
#     h = file_hash(file_path)

#     if vs.get(where={"file_hash": h}, limit=1)["ids"]:
#         print(f"Skip: '{os.path.basename(file_path)}' already stored")
#         return 0

#     docs = load_document(file_path)
#     for d in docs:
#         d.metadata["file_hash"] = h

#     splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=100)
#     chunks = splitter.split_documents(docs)

#     ids = [f"{h}_{i}" for i in range(len(chunks))]
#     vs.add_documents(chunks, ids=ids)
#     print(f"Stored {len(chunks)} chunks from '{os.path.basename(file_path)}'")
#     return len(chunks)


# def search(query, k=3, embeddings=None):
#     vs = get_vectorstore(embeddings)
#     return vs.similarity_search(query, k=k)


# if __name__ == "__main__":
#     ingest_file("uploads/test.pdf")
#     ingest_file("uploads/test.txt")
#     ingest_file("uploads/test.pdf")          # dobara, skip hona chahiye

#     vs = get_vectorstore()
#     print("Total chunks in DB:", vs._collection.count())

#     for d in search("What is the minimum attendance?"):
#         print("-", d.metadata.get("file"), "| page", d.metadata.get("page"), "|", d.page_content[:60].replace("\n", " "))





import os
import hashlib
from functools import lru_cache
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from loaders import load_document


DB_DIR = "chroma_db"


@lru_cache(maxsize=1)
def get_embeddings():
    # Pehli baar model download hota hai, isliye import yahin andar rakha hai
    from langchain_huggingface import HuggingFaceEmbeddings
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


def get_vectorstore(embeddings=None):
    embeddings = embeddings or get_embeddings()
    return Chroma(
        collection_name="documents",
        embedding_function=embeddings,
        persist_directory=DB_DIR,
    )


def file_hash(file_path):
    # File ke andar ke content ka fingerprint
    sha = hashlib.sha256()
    with open(file_path, "rb") as f:
        sha.update(f.read())
    return sha.hexdigest()[:16]


def ingest_file(file_path, embeddings=None):
    vs = get_vectorstore(embeddings)
    h = file_hash(file_path)

    # Ye file pehle se store hai?
    if vs.get(where={"file_hash": h}, limit=1)["ids"]:
        print(f"Skip: '{os.path.basename(file_path)}' already stored")
        return 0

    docs = load_document(file_path)
    for d in docs:
        d.metadata["file_hash"] = h

    splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=100)
    chunks = splitter.split_documents(docs)

    ids = [f"{h}_{i}" for i in range(len(chunks))]
    vs.add_documents(chunks, ids=ids)
    print(f"Stored {len(chunks)} chunks from '{os.path.basename(file_path)}'")
    return len(chunks)


def search(query, k=3, embeddings=None):
    vs = get_vectorstore(embeddings)
    return vs.similarity_search(query, k=k)


if __name__ == "__main__":
    ingest_file("uploads/test.pdf")
    ingest_file("uploads/test.txt")
    ingest_file("uploads/test.pdf")          # dobara, skip hona chahiye

    vs = get_vectorstore()
    print("Total chunks in DB:", vs._collection.count())

    for d in search("What is the minimum attendance?"):
        print("-", d.metadata.get("file"), "| page", d.metadata.get("page"), "|", d.page_content[:60].replace("\n", " "))