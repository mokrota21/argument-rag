from cores.tables.base import Base, after_create
from sqlalchemy import Integer, String, CheckConstraint, DateTime, func, UniqueConstraint, event, UUID
import uuid
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from pgvector.sqlalchemy import Vector

class TextChunkEmbedding(Base):
    __tablename__ = "text_chunk_embedding"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    content: Mapped[str] = mapped_column(String, nullable=False)
    embedding: Mapped[list[float]] = mapped_column(Vector(3072), nullable=False)
