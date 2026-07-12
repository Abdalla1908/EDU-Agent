import os, io, re, hashlib, PyPDF2
from pathlib import Path

import chromadb, chromadb.config as chroma_config
from sentence_transformers import SentenceTransformer

class RAGPipeline:
    EMBEDDER = 'all-MiniLM-L6-v2'
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 80
    TOP_K = 4

    def __init__(
            self,
            chroma_directory: Path = 'Data',
            collection_name:  str  = 'course_docs'
        ):

        self._chroma_directory = Path(chroma_directory)
        self._collection_name = collection_name

        self._embedder = None     # SentenceTransformer
        self._client_api = None   # chromadb.ClientAPI
        self._collection = None   # chromadb.Collection

    def _get_embedder(self):
        if self._embedder is None:
            self._embedder = SentenceTransformer(self.EMBEDDER)
        return self._embedder

    def _get_collection(self):
        if self._collection is None:
            self._chroma_directory.mkdir(parents=True, exist_ok=True)
            os.chmod(self._chroma_directory, 0o755)
            self._client_api = chromadb.PersistentClient(
                path=str(self._chroma_directory),
                settings=chroma_config.Settings(anonymized_telemetry=False, allow_reset=True),
            )
            self._collection = self._client_api.get_or_create_collection(
                name=self._collection_name,
                metadata={'hnsw:space': 'cosine'},
            )
        return self._collection

    def _clean(self, text: str) -> str:
        return re.sub(r'\s+', ' ', text).strip()

    def _chunk(self, text: str) -> list[str]:
        chunks, start = [], 0
        while start < len(text):
            chunks.append(text[start:start + self.CHUNK_SIZE])
            start += self.CHUNK_SIZE - self.CHUNK_OVERLAP
        return [c for c in chunks if len(c.strip()) > 30]

    def _doc_id(self, filename: str, chunk_idx: int) -> str:
        return f'{hashlib.md5(filename.encode()).hexdigest()[:8]}_{chunk_idx}'

    def ingest_text(self, text: str, source_name: str) -> int:
        text = self._clean(text)
        chunks = self._chunk(text)
        if not chunks:
            return 0

        embedder = self._get_embedder()
        collection = self._get_collection()

        embeddings = embedder.encode(chunks, show_progress_bar=False).tolist()
        ids = [self._doc_id(source_name, i) for i in range(len(chunks))]
        metadatas = [{'source': source_name, 'chunk': i} for i in range(len(chunks))]

        collection.upsert(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return len(chunks)

    def ingest_pdf(self, file_bytes: bytes, filename: str) -> int:
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            text = ' '.join(page.extract_text() or '' for page in reader.pages)
        except Exception as e:
            raise RuntimeError(f'PDF Parsing Failed: {e}')
        return self.ingest_text(text, filename)

    def retrieve(self, query: str, top_k: int = TOP_K) -> list[dict]:
        collection = self._get_collection()
        if collection.count() == 0:
            return []

        q_vec = self._get_embedder().encode([query], show_progress_bar=False).tolist()
        results = collection.query(
            query_embeddings=q_vec,
            n_results=min(top_k, collection.count()),
            include=['documents', 'metadatas', 'distances'],
        )

        return [
            {
                'text': doc,
                'source': meta.get('source', 'unknown'),
                'score': round(1 - dist, 3),
            }
            for doc, meta, dist in zip(
                results['documents'][0],
                results['metadatas'][0],
                results['distances'][0],
            )
        ]

    def format_context(self, chunks: list[dict]) -> str:
        if not chunks:
            return 'No relevant documents found.'
        return '\n\n'.join(
            f"[Excerpt {i} — source: {c['source']}]\n{c['text']}"
            for i, c in enumerate(chunks, 1)
        )

    def list_sources(self) -> list[str]:
        collection = self._get_collection()
        if collection.count() == 0:
            return []
        results = collection.get(include=['metadatas'])
        return sorted({m.get('source', '') for m in results['metadatas']})

    def collection_size(self) -> int:
        return self._get_collection().count()

    def reset(self):
        if self._collection is None:
            _ = self._get_collection()
        
        self._client_api.delete_collection(self._collection_name)
        self._collection = self._client_api.get_or_create_collection(
            name=self._collection_name,
            metadata={'hnsw:space': 'cosine'},
        )