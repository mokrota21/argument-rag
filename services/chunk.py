import __future__
import re
class Chunker:
    def __init__(self, text: str, chunk_size: int):
        self.text = self._normalize_text(text)
        self.current_pos = 0
        self.chunk_size = chunk_size

    def _normalize_text(self, text: str) -> str:
        # Remove linebreaks
        result = re.sub(r"\n+", " ", text)
        return result
    
    def next(self):
        chunk = self.text[self.current_pos:self.current_pos + self.chunk_size]
        chunk = self._normalize_text(chunk)
        self.current_pos += self.chunk_size
        return chunk

    def full_text(self):
        res = []
        for i in range(0, len(self.text), self.chunk_size):
            res.append(self.text[i:i + self.chunk_size])
        return res