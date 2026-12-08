"""Build the reusable model, index, provider client and citation resolver once."""

from app.assistant import GroundedAssistant, PolicyAssistant
from app.citations import CitationResolver
from app.config import Settings, get_gemini_api_key
from app.document_loader import load_policies
from app.embeddings import EmbeddingEncoder, embed_corpus
from app.llm import GeminiGenerator
from app.retriever import Retriever
from app.vector_store import VectorStore


def build_service(settings: Settings) -> GroundedAssistant:
    get_gemini_api_key()
    sections = load_policies(settings.policy_dir)
    encoder = EmbeddingEncoder(settings.embedding_model, settings.embedding_threads, settings.embedding_revision)
    store = VectorStore(embed_corpus(sections, encoder))
    generator = GeminiGenerator.from_settings(settings)
    assistant = PolicyAssistant(Retriever(encoder, store, settings.top_k), generator,
                                settings.request_timeout)
    return GroundedAssistant(assistant, CitationResolver(sections))
