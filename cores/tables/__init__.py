# Import all table models to ensure they register with Base.metadata
from cores.tables.base import Base, after_create
from cores.tables.text_chunk_embedding import TextChunkEmbedding
__all__ = ["Base", "after_create", "TextChunkEmbedding"]

