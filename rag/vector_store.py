"""
Vector store management for RAG system.
"""
from typing import List, Dict, Any, Optional
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from config import settings
import os


class VectorStoreManager:
    """Manages vector store for document retrieval."""

    def __init__(self, collection_name: str = "enterprise_knowledge"):
        """
        Initialize vector store.

        Args:
            collection_name: Name of the collection in vector store
        """
        self.embeddings = OpenAIEmbeddings(
            api_key=settings.openai_api_key,
            model=settings.openai_embedding_model
        )

        # Ensure persist directory exists
        os.makedirs(settings.chroma_persist_directory, exist_ok=True)

        self.vectorstore = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings,
            persist_directory=settings.chroma_persist_directory
        )

    def add_documents(self, documents: List[Dict[str, Any]]) -> List[str]:
        """
        Add documents to vector store.

        Args:
            documents: List of documents with 'content' and 'metadata' keys

        Returns:
            List of document IDs
        """
        docs = [
            Document(
                page_content=doc["content"],
                metadata=doc.get("metadata", {})
            )
            for doc in documents
        ]

        ids = self.vectorstore.add_documents(docs)
        return ids

    def search(
        self,
        query: str,
        k: int = 5,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant documents.

        Args:
            query: Search query
            k: Number of results to return
            filter: Metadata filter

        Returns:
            List of relevant documents with scores
        """
        if filter:
            results = self.vectorstore.similarity_search_with_score(
                query,
                k=k,
                filter=filter
            )
        else:
            results = self.vectorstore.similarity_search_with_score(query, k=k)

        return [
            {
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": score
            }
            for doc, score in results
        ]

    def search_by_metadata(
        self,
        metadata_filter: Dict[str, Any],
        k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search documents by metadata only.

        Args:
            metadata_filter: Metadata to filter by
            k: Number of results

        Returns:
            List of matching documents
        """
        results = self.vectorstore.get(where=metadata_filter, limit=k)

        return [
            {
                "content": doc.page_content,
                "metadata": doc.metadata
            }
            for doc in results.get("documents", [])
        ]

    def delete_by_metadata(self, metadata_filter: Dict[str, Any]) -> None:
        """
        Delete documents matching metadata filter.

        Args:
            metadata_filter: Metadata to filter by
        """
        self.vectorstore.delete(where=metadata_filter)

    def clear(self) -> None:
        """Clear all documents from the collection."""
        self.vectorstore.delete_collection()


class RAGRetriever:
    """Advanced RAG retrieval with re-ranking and filtering."""

    def __init__(self, vector_store: VectorStoreManager):
        """
        Initialize RAG retriever.

        Args:
            vector_store: Vector store manager instance
        """
        self.vector_store = vector_store
        self.llm = None  # Can add re-ranking model here

    def retrieve(
        self,
        query: str,
        k: int = 5,
        metadata_filter: Optional[Dict[str, Any]] = None,
        min_score: float = 0.0
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents with advanced filtering.

        Args:
            query: Search query
            k: Number of results
            metadata_filter: Optional metadata filter
            min_score: Minimum similarity score threshold

        Returns:
            List of relevant documents
        """
        results = self.vector_store.search(query, k=k * 2, filter=metadata_filter)

        # Filter by minimum score
        filtered_results = [
            doc for doc in results
            if doc["score"] >= min_score
        ]

        # Take top k after filtering
        return filtered_results[:k]

    def retrieve_with_context(
        self,
        query: str,
        k: int = 5,
        metadata_filter: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Retrieve documents and format as context for LLM.

        Args:
            query: Search query
            k: Number of results
            metadata_filter: Optional metadata filter

        Returns:
            Dictionary with context and sources
        """
        documents = self.retrieve(query, k=k, metadata_filter=metadata_filter)

        # Format context
        context_parts = []
        sources = []

        for i, doc in enumerate(documents, 1):
            context_parts.append(f"[Document {i}]\n{doc['content']}")
            sources.append({
                "id": i,
                "metadata": doc["metadata"],
                "score": doc["score"]
            })

        context = "\n\n".join(context_parts)

        return {
            "context": context,
            "sources": sources,
            "num_documents": len(documents)
        }
