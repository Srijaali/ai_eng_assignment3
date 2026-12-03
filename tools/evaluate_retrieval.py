"""Run the same five questions at K=3 on baseline and section collections."""
import json
from pathlib import Path
import numpy as np
from server.retrieval import open_collection, query_records
from server.indexer import EMBEDDING_FUNCTION

# Labels fixed from source inspection, before evaluating. Relevance means a hit
# contains a directly useful answer, not merely a topic word. Coverage counts
# explicit required evidence fragments. These five manual labels are a small test.
CASES = [
 {'question': 'What time do you close on Friday?',
  'labels': {'hours_access.txt': ['WHEN WE ARE OPEN']}, 'facts': ['Friday: 8:00 to 22:00']},
 {'question': 'What fully plant based food can I order?',
  'labels': {'allergens.txt': ['WITHOUT ANIMAL PRODUCTS'], 'menu_food.txt': ['ALL DAY PLATES','SANDWICHES']},
  'facts': ['mushroom toast if we leave off the butter','roasted vegetable','rice porridge']},
 {'question': 'What is the price of the thick drinking chocolate?',
  'labels': {'menu_drinks.txt': ['TEA AND OTHER THINGS']}, 'facts': ['Thick drinking chocolate - $4.80']},
 {'question': 'Are pastries safe for a severe nut allergy?',
  'labels': {'allergens.txt': ['NUTS','A NOTE ON THE KITCHEN']},
  'facts': ['same\nsurface', 'cannot promise', 'free from traces']},
 {'question': 'Can I bring my dog and sit outdoors?',
  'labels': {'faq.txt': ['ANIMALS']}, 'facts': ['Dogs are welcome on the small terrace', 'not\ninside']},
]


def main() -> None:
    out=Path('evidence/part_a'); out.mkdir(parents=True, exist_ok=True)
    results={}
    for name in ('documents','chunks'):
        collection=open_collection(name); rows=[]
        for case in CASES:
            hits=query_records(collection,case['question'],3)
            for hit in hits:
                meta=hit['metadata']; sections=case['labels'].get(meta['source'], [])
                hit['relevant']=bool(sections) and (name=='documents' or meta['section'] in sections)
            text='\n'.join(h['text'] for h in hits).lower()
            found=[f for f in case['facts'] if f.lower() in text]
            rows.append({'query':case['question'],'hits':hits,'precision_at_3':sum(h['relevant'] for h in hits)/3,
                         'retrieved_characters':sum(len(h['text']) for h in hits),
                         'evidence_coverage':len(found)/len(case['facts']),
                         'sufficient_for_required_facts':len(found)==len(case['facts']),
                         'required_facts':case['facts'],'found_facts':found})
        results[name]=rows
        (out/f'{name}.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
    summary={name:{'mean_precision_at_3':np.mean([r['precision_at_3'] for r in rows]),
                   'mean_evidence_coverage':np.mean([r['evidence_coverage'] for r in rows]),
                   'mean_characters':np.mean([r['retrieved_characters'] for r in rows])}
             for name,rows in results.items()}
    (out/'comparison.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2))
    collection=open_collection('documents')
    query='犬を連れて行ってもいいですか？'
    docs=collection.get()
    keyword=[i for i,t in zip(docs['ids'],docs['documents']) if query in t]
    semantic={'query':query,'english_gloss':'May I bring a dog?',
              'keyword_method':'exact full-query substring (case sensitive)',
              'keyword_hits':keyword,'semantic_hits':query_records(collection,query,1),
              'limitation':'This tests cross-language exact matching, not BM25 or translated keyword search.'}
    (out/'semantic.json').write_text(json.dumps(semantic,indent=2,ensure_ascii=False))
    # Verify the metric numerically rather than repeating the starter comment.
    q='Do you have oat milk?'; hit=query_records(collection,q,1)[0]
    a=np.asarray(EMBEDDING_FUNCTION(['query: '+q])[0],dtype=float)
    b=np.asarray(collection.get(ids=[hit['id']],include=['embeddings'])['embeddings'][0],dtype=float)
    metric={'configuration':collection.configuration,'reported':hit['distance'],
            'manual_squared_l2':float(np.sum((a-b)**2)),
            'manual_cosine_distance':float(1-np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b))),
            'query_norm':float(np.linalg.norm(a)),'document_norm':float(np.linalg.norm(b))}
    (out/'metric.json').write_text(json.dumps(metric,indent=2,default=str)); print(json.dumps(metric,indent=2,default=str))

if __name__=='__main__': main()
