from pathlib import Path
from server.retrieval import section_chunks, open_collection, query_records
from server.config import CONFIG


def test_source_sections_and_warning():
    for name in ('menu_food.txt', 'allergens.txt'):
        chunks=section_chunks(CONFIG['documents_path']/name)
        assert chunks
        assert len({c['id'] for c in chunks})==len(chunks)
        for c in chunks:
            assert c['metadata']['source']==name
            assert c['metadata']['line_start']<=c['metadata']['line_end']
            assert 'cannot describe any item as free from traces' in c['text']
    food=section_chunks(CONFIG['documents_path']/'menu_food.txt')
    assert len(food)==3
    assert 'Soft scrambled eggs' in food[0]['text']
    assert 'thirty minutes before closing' in food[0]['text']


def test_no_headings(tmp_path):
    path=tmp_path/'plain.txt'; path.write_text('Just one paragraph.')
    assert section_chunks(path)[0]['text']=='Just one paragraph.'


def test_actual_retrieval():
    baseline=open_collection('documents'); chunks=open_collection('chunks')
    assert baseline.count()==7
    hit=query_records(chunks,'What time do you close on Friday?',1)[0]
    assert hit['metadata']['source']=='hours_access.txt'
    assert 'Friday: 8:00 to 22:00' in hit['text']
    assert hit['distance']>=0


def test_query_constraints():
    import pytest
    for q,k in [('',1),('x',0),('x',8),('x',True),('x','3')]:
        with pytest.raises(ValueError): query_records(None,q,k)
