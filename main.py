from cores.settings import settings
from cores.tables.text_chunk_embedding import TextChunkEmbedding
from sqlalchemy.orm import Session
from sqlalchemy import select
from services import embed_text
engine = settings.get_pg_engine()

query = "The boss said: 'Why should I give you a raise? Do you see any reason why I should?'"
embedding = embed_text(query)

with Session(engine) as session:
    stmt = (
        select(
            TextChunkEmbedding.content,
            TextChunkEmbedding.embedding.l2_distance(embedding).label("distance"),
        )
        .order_by(TextChunkEmbedding.embedding.l2_distance(embedding))
        .limit(5)
    )

    result = session.execute(stmt).mappings()

rows = [dict(r) for r in result]

import json
with open("results.json", "w") as f:
    json.dump(rows, f, indent=4)