"""Assignment Part A: section retrieval alongside the unchanged file baseline."""
import re
from pathlib import Path
from server.config import CONFIG


def section_chunks(path: Path) -> list[dict]:
    """Keep uppercase-headed sections intact and retain source line ranges.

    Food and dietary sections carry the complete shared-kitchen warning. This
    deliberately costs some tokens rather than presenting an isolated safe item.
    """
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()
    headings = [i for i, line in enumerate(lines) if line.strip() and line.isupper()]
    if not headings:
        return [{'id': path.name + ':1', 'text': text,
                 'metadata': {'source': path.name, 'section': 'FULL DOCUMENT',
                              'line_start': 1, 'line_end': len(lines)}}]
    warnings = ''
    if path.name in {'menu_food.txt', 'allergens.txt'}:
        allergy = (path.parent / 'allergens.txt').read_text(encoding='utf-8')
        warnings = allergy[allergy.index('A NOTE ON THE KITCHEN'):].strip()
        warnings = '\n\n[Shared safety context from allergens.txt]\n' + warnings
    chunks = []
    for number, start in enumerate(headings):
        end = headings[number + 1] if number + 1 < len(headings) else len(lines)
        body = '\n'.join(lines[start:end]).strip()
        chunks.append({'id': f'{path.name}:{start+1}',
                       'text': lines[0] + '\n\n' + body + warnings,
                       'metadata': {'source': path.name, 'section': lines[start],
                                    'line_start': start+1, 'line_end': end,
                                    'safety_source': 'allergens.txt' if warnings else ''}})
    return chunks


def open_collection(name: str = 'chunks'):
    """Open an existing index; importing this module does not load a model."""
    import chromadb
    from server.indexer import EMBEDDING_FUNCTION
    return chromadb.PersistentClient(path=str(CONFIG['chroma_path'])).get_collection(
        name, embedding_function=EMBEDDING_FUNCTION)


def index_chunks() -> int:
    """Upsert our separate index, leaving the baseline documents untouched."""
    import chromadb
    from server.indexer import EMBEDDING_FUNCTION
    client = chromadb.PersistentClient(path=str(CONFIG['chroma_path']))
    collection = client.get_or_create_collection('chunks', embedding_function=EMBEDDING_FUNCTION,
                                                configuration={'hnsw': {'space': 'cosine'}})
    chunks = [c for p in sorted(CONFIG['documents_path'].glob('*.txt')) for c in section_chunks(p)]
    # Remove only stale assignment IDs, never the user's source documents.
    stale = set(collection.get()['ids']) - {c['id'] for c in chunks}
    if stale:
        collection.delete(ids=sorted(stale))
    collection.upsert(ids=[c['id'] for c in chunks],
                      documents=['passage: ' + c['text'] for c in chunks],
                      metadatas=[c['metadata'] for c in chunks])
    return len(chunks)


def query_records(collection, query: str, top_k: int) -> list[dict]:
    """Return actual distances, source metadata and complete retrieved text."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError('query must be a nonempty string')
    if type(top_k) is not int or not 1 <= top_k <= 7:
        raise ValueError('top_k must be an integer from 1 to 7')
    if not collection.count():
        return []
    result = collection.query(query_texts=['query: ' + query],
                              n_results=min(top_k, collection.count()))
    return [dict(id=i, text=t, metadata=m or {}, distance=float(d))
            for i,t,m,d in zip(result['ids'][0],result['documents'][0],
                               result['metadatas'][0],result['distances'][0])]


if __name__ == '__main__':
    print(f'Indexed {index_chunks()} section chunks (baseline preserved).')
