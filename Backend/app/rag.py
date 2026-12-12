from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE = Path(__file__).resolve().parents[1]
POLICY_DIR = BASE / "policies"
CHROMA_DIR = BASE / "chroma_db"
COLLECTION = "reconmate_policies"
MAX_DISTANCE = 0.7


class NomicEmbeddings(OllamaEmbeddings):
    def embed_documents(self, texts):
        return super().embed_documents([f"search_document: {t}" for t in texts])

    def embed_query(self, text):
        return super().embed_query(f"search_query: {text}")


def get_store():
    return Chroma(
        collection_name=COLLECTION,
        embedding_function=NomicEmbeddings(model="nomic-embed-text"),
        persist_directory=str(CHROMA_DIR),
    )


def load_chunks():
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=60,
        separators=["\n## ", "\n\n", "\n", " "],
    )
    chunks = []
    for path in sorted(POLICY_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = text.splitlines()[0].lstrip("# ").strip()
        for piece in splitter.split_text(text):
            chunks.append(
                Document(
                    page_content=f"{title}\n\n{piece}",
                    metadata={"source": path.name},
                )
            )
    return chunks


def build_index():
    chunks = load_chunks()
    if not chunks:
        raise RuntimeError(f"No policy files found in {POLICY_DIR}")
    store = get_store()
    store.reset_collection()
    store.add_documents(chunks)
    return len(chunks)


def search_policies(query, k=3, max_distance=MAX_DISTANCE):
    store = get_store()
    results = store.similarity_search_with_score(query, k=k)
    return [
        {
            "source": doc.metadata["source"],
            "text": doc.page_content,
            "distance": round(float(score), 3),
        }
        for doc, score in results
        if score <= max_distance
    ]