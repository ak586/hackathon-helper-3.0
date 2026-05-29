from pathlib import Path

from langchain_chroma import Chroma
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.prompts.system_prompts import RAG_SYSTEM_PROMPT
from backend.services.llm_service import get_embeddings, get_llm
from backend.utils.config import get_settings

settings = get_settings()

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
DEFAULT_TOP_K = 5
SHARED_NAMESPACE = "shared_knowledge_base"


def build_user_namespace(user_id: str) -> str:
    """Keeps each user's private knowledge base in its own folder."""
    return f"user_{user_id}"


def get_shared_namespace() -> str:
    """Single shared namespace for admin-curated documents."""
    return SHARED_NAMESPACE


def _vectorstore_root() -> Path:
    """
    Resolve the root path once from config.
    Using a relative project path keeps local runs and Docker behavior aligned.
    """
    root = Path(settings.VECTORSTORE_DIR).expanduser()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _namespace_path(namespace: str) -> str:
    """
    Each namespace gets its own Chroma folder so persistence is easy to reason about.
    If someone asks where the data lives, this is the single answer.
    """
    path = _vectorstore_root() / namespace
    path.mkdir(parents=True, exist_ok=True)
    return str(path)


def _get_vectorstore(namespace: str) -> Chroma:
    return Chroma(
        persist_directory=_namespace_path(namespace),
        embedding_function=get_embeddings(),
    )


def _split_into_documents(text: str, source: str) -> list[Document]:
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        is_separator_regex=False,
    )
    chunks = text_splitter.split_text(text)
    return [Document(page_content=chunk, metadata={"source": source}) for chunk in chunks]


def _similarity_search(namespace: str, question: str, limit: int) -> list[tuple[Document, float]]:
    namespace_dir = _vectorstore_root() / namespace
    if not namespace_dir.exists():
        return []

    vectorstore = _get_vectorstore(namespace)
    return vectorstore.similarity_search_with_relevance_scores(question, k=limit)


def add_documents_to_namespace(text: str, source: str, namespace: str) -> tuple[bool, str]:
    """
    Returns a success flag and a human-readable message so routes can report
    the real outcome instead of claiming success after a failed write.
    """
    try:
        documents = _split_into_documents(text, source)
        if not documents:
            return False, "No text chunks were created for embedding."

        vectorstore = _get_vectorstore(namespace)
        vectorstore.add_documents(documents)
        return True, f"Stored {len(documents)} chunks in namespace '{namespace}'."
    except Exception as exc:
        return False, f"Failed to store documents in RAG: {exc}"


def add_documents_to_rag(text: str, source: str, user_id: str) -> tuple[bool, str]:
    """Convenience wrapper for a user's private knowledge base."""
    return add_documents_to_namespace(text, source, build_user_namespace(user_id))


def add_documents_to_shared_rag(text: str, source: str) -> tuple[bool, str]:
    """Shared, admin-managed knowledge base used by every user during retrieval."""
    return add_documents_to_namespace(text, source, get_shared_namespace())


def _get_relevant_documents(question: str, user_id: str, limit: int = DEFAULT_TOP_K) -> list[Document]:
    """
    We search both the user's private namespace and the shared namespace, then
    keep only the strongest matches. That makes the retrieval path easy to explain:
    personal context first, shared knowledge included when relevant.
    """
    combined_results: list[tuple[Document, float]] = []
    combined_results.extend(_similarity_search(build_user_namespace(user_id), question, limit))
    combined_results.extend(_similarity_search(get_shared_namespace(), question, limit))

    if not combined_results:
        return []

    combined_results.sort(key=lambda item: item[1], reverse=True)
    return [document for document, _score in combined_results[:limit]]


def query_rag(question: str, user_id: str) -> str:
    try:
        documents = _get_relevant_documents(question, user_id)
        if not documents:
            return "I cannot answer this based on the provided documents."

        prompt = PromptTemplate(
            template=RAG_SYSTEM_PROMPT,
            input_variables=["context", "question"],
        )

        document_chain = create_stuff_documents_chain(get_llm(), prompt)
        response = document_chain.invoke({"context": documents, "question": question})
        return response
    except Exception as exc:
        return f"Error querying RAG: {exc}"
