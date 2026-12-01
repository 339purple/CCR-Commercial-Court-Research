"""Exercise real local RAG across distinct questions; no mocked or canned answers."""
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUERIES = [
    ('Is pre-institution mediation mandatory in commercial suits?', 'patil-2022', ('mandatory', 'urgent')),
    ('Who decides stamping objections in arbitration agreements?', 'interplay-2023', ('tribunal',)),
    ('Can an interested party appoint a sole arbitrator?', 'perkins-2019', ('arbitrator',)),
    ('Does a rise in costs or commercial hardship frustrate a contract?', 'energy-2017', ('contract',)),
    ('Are landlord tenant disputes arbitrable?', 'vidya-2020', ('transfer of property',)),
]


def request(path, query):
    req = urllib.request.Request('http://127.0.0.1:8766' + path, data=json.dumps({'query':query}).encode(), headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req, timeout=150) as response:
        return json.load(response)


def main():
    outcomes = []
    for question, expected, terms in QUERIES:
        began = time.monotonic()
        result = request('/api/brief', question)
        assert result['mode'] == 'generated', 'A live answer model is required'
        assert result['sources'][0]['id'] == expected, question
        assert all(term in result['answer'].lower() for term in terms), question
        if expected == 'perkins-2019':
            assert not result['answer'].lower().startswith('an interested party may appoint'), 'Interested-party appointment was incorrectly allowed'
        if expected == 'patil-2022':
            assert 'commercial courts act' in result['answer'].lower(), 'Section 12A was assigned to the wrong Act'
        if expected == 'interplay-2023':
            assert not result['answer'].lower().startswith('the court decides'), 'Stamping objection was incorrectly assigned to the court'
        outcomes.append({'query':question, 'seconds':round(time.monotonic()-began,2), **result})
        (ROOT/'artifacts/live-generation-final.json').write_text(json.dumps(outcomes,ensure_ascii=False,indent=2))
        print(question, f"({outcomes[-1]['seconds']}s)", flush=True)
        print(result['answer'], flush=True)
    assert len({r['answer'] for r in outcomes}) == len(QUERIES), 'Questions received duplicate answers'
    for query in ('Explain binary search in C++', 'What is the capital of France?'):
        result = request('/api/brief',query)
        assert not result['sources'], 'Unrelated questions must not recycle legal sources'
    print('Five distinct cited answers and two unsupported questions passed. Human legal review still required.',flush=True)


if __name__ == '__main__':
    main()
