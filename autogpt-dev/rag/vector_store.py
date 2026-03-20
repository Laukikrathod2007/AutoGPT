import os
import faiss
import numpy as np
import pickle
from config import config
from .embedder import get_embedding

class VectorStore:
    def __init__(self, dimension: int = None):
        if dimension is None:
            self.dimension = 768 if config.USE_OLLAMA else 1536
        else:
            self.dimension = dimension
        self.index_path = os.path.join(config.VECTOR_STORE_PATH, "faiss.index")
        self.meta_path = os.path.join(config.VECTOR_STORE_PATH, "meta.pkl")
        
        self.index = None
        self.metadata = []
        self._load_or_create()
        
    def _load_or_create(self):
        if os.path.exists(self.index_path) and os.path.exists(self.meta_path):
            self.index = faiss.read_index(self.index_path)
            with open(self.meta_path, 'rb') as f:
                self.metadata = pickle.load(f)
        else:
            self.index = faiss.IndexFlatL2(self.dimension)
            self.metadata = []
            
    def add_chunks(self, chunks: list[dict]):
        if not chunks:
            return
            
        embeddings = []
        valid_chunks = []
        
        for idx, chunk in enumerate(chunks):
            # Combine relevant metadata into embeddable string
            text_to_embed = f"Type: {chunk.get('type')} Name: {chunk.get('name')}\n{chunk.get('content')}"
            emb = get_embedding(text_to_embed)
            embeddings.append(emb)
            # Store chunk ID to match with vector
            chunk["id"] = len(self.metadata) + idx
            valid_chunks.append(chunk)
            
        if embeddings:
            vectors = np.array(embeddings).astype('float32')
            self.index.add(vectors)
            self.metadata.extend(valid_chunks)
            self.save()
            
    def search(self, query: str, top_k: int = 5) -> list[dict]:
        if self.index.ntotal == 0:
            return []
            
        query_emb = np.array([get_embedding(query)]).astype('float32')
        # L2 search requires smallest distance, which corresponds to highest score in other metrics
        distances, indices = self.index.search(query_emb, top_k)
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx != -1 and idx < len(self.metadata):
                res = self.metadata[idx].copy()
                # Store distance safely
                res["score"] = float(dist)
                results.append(res)
                
        return results
        
    def save(self):
        faiss.write_index(self.index, self.index_path)
        with open(self.meta_path, 'wb') as f:
            pickle.dump(self.metadata, f)
            
    def clear(self):
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []
        self.save()

# Global singleton
db = VectorStore()
