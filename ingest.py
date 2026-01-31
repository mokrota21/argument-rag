import logging
from pathlib import Path
from services import Chunker, embed_text
from cores.settings import settings
import tiktoken
from cores.tables.text_chunk_embedding import TextChunkEmbedding
from sqlalchemy.orm import Session
logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

BOOK_PATH = Path(__file__).parent / "never-split-the-difference.markdown"

def estimate_embedding_cost(text_list):
    # text-embedding-3-large uses the cl100k_base encoding
    encoding = tiktoken.get_encoding("cl100k_base")
    
    # Pricing per 1,000 tokens (USD)
    price_per_1k = 0.00013 
    
    total_tokens = 0
    for text in text_list:
        total_tokens += len(encoding.encode(text))
    
    estimated_cost = (total_tokens / 1000) * price_per_1k
    
    logger.info(f"Total Tokens: {total_tokens}")
    logger.info(f"Estimated Cost: ${estimated_cost:.6f}")
    return estimated_cost

def main():
    logger.info("Starting argument support module")
    # Load book
    logger.info("Loading book")
    with open(BOOK_PATH, "r", encoding="utf-8") as file:
        book_content = file.read()
    logger.info(f"Book loaded with {len(book_content)} characters")

    # Chunk book
    logger.info("Chunking book")
    chunks = Chunker(book_content, settings.chunk_size).full_text()
    logger.info(f"Book chunked into {len(chunks)} chunks")

    while True:
        # Ask how many chunks
        num_chunks = int(input("How many chunks do you want to embed? "))
        if num_chunks > len(chunks):
            logger.error(f"Number of chunks to embed is greater than the number of chunks in the book")
            continue
        # Estimate price
        estimate_embedding_cost(chunks[:num_chunks])

        # Receive confirmation
        confirmation = input("Do you want to proceed with the embedding? (y/n) ")
        if confirmation == "y":
            chunks = chunks[:num_chunks]
            break
        else:
            continue

    # Embed chunks
    logger.info("Embedding chunks")
    embeddings = [embed_text(chunk) for chunk in chunks]
    logger.info(f"Chunks embedded with {len(embeddings)} embeddings")

    # Save just in case
    import json
    with open("tmp.json", "w") as f:
        json.dump(embeddings, f)

    # Save in PG database
    logger.info("Saving chunks in PG database")
    with Session(settings.get_pg_engine()) as session:
        for chunk, embedding in zip(chunks, embeddings):
            session.add(TextChunkEmbedding(content=chunk, embedding=embedding))
        session.commit()
    logger.info("Chunks saved in PG database")

if __name__ == "__main__":
    main()
