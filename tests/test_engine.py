import copy
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import server


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.case = dict(id='test', title='Test authority', court='Test court', date='2024-01-01', subject='Test', citation='Test citation', source_url='https://example.org/test.pdf', pages=[dict(page=1, text='Actual judgment text.')])

    def test_valid_and_does_not_mutate(self):
        original = copy.deepcopy(self.case)
        self.assertEqual(server.validate_cases([self.case]), [self.case])
        self.assertEqual(original, self.case)

    def test_rejects_malformed_imports(self):
        for field, value in [('id',''), ('date','not-a-date'), ('date','20240101'), ('date','2024-99-01'), ('source_url','javascript:alert(1)'), ('source_url','https://user:pass@example.org/x'), ('pages',[]), ('pages',[{'page':True,'text':'a'}]), ('pages',[{'page':1,'text':''}])]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                server.validate_cases([{**self.case, field:value}])
        for payload in [None, {}, [], [self.case, self.case]]:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                server.validate_cases(payload)


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = server.Engine()

    def test_normalized_embeddings_and_token_limit(self):
        engine = self.engine
        self.assertEqual(engine.vectors.shape[1], 384)
        self.assertTrue(engine.np.allclose(engine.np.linalg.norm(engine.vectors, axis=1), 1, atol=1e-5))
        lengths = [len(engine.model.tokenizer(c['text'])['input_ids']) for c in engine.chunks]
        self.assertLessEqual(max(lengths), 256)
        self.assertTrue(engine.np.isfinite(engine.vectors).all())

    def test_cached_index_avoids_reencoding(self):
        with patch.object(self.engine.model, 'encode', side_effect=AssertionError('Cache was not reused')):
            chunks, vectors = self.engine.index(self.engine.cases)
        self.assertEqual(chunks, self.engine.chunks)
        self.assertTrue(self.engine.np.array_equal(vectors, self.engine.vectors))

    def test_search_input_boundaries(self):
        for payload in [{}, {'query':''}, {'query':5}, {'query':'word '*600}, {'query':'test','court':[]}, {'query':'test','after':'2024-03-01','before':'2020-01-01'}]:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                self.engine.search(payload)

    def test_metadata_filters_and_empty_results(self):
        result = self.engine.search({'query':'mediation','subject':'Commercial procedure','after':'2020-01-01','before':'2023-01-01'})['results']
        self.assertEqual([r['id'] for r in result], ['patil-2022'])
        self.assertEqual(self.engine.search({'query':'mediation','court':'Unknown court'})['results'], [])

    def test_retrieval_smoke_probes(self):
        probes = [
            ('Is pre-institution mediation mandatory in commercial suits?', 'patil-2022'),
            ('Can a commercial suit skip mediation when urgent interim relief is sought?', 'patil-2022'),
            ('What happens to a plaint filed without Section 12A mediation?', 'patil-2022'),
            ('Who decides stamping objections in arbitration agreements?', 'interplay-2023'),
            ('Is an unstamped arbitration agreement void or is non-stamping curable?', 'interplay-2023'),
            ('Was the five judge NN Global decision overruled?', 'interplay-2023'),
            ('Can an interested party appoint a sole arbitrator?', 'perkins-2019'),
            ('Can HSCC appoint its own sole arbitrator in a dispute?', 'perkins-2019'),
            ('What does Perkins Eastman say about unilateral appointment?', 'perkins-2019'),
            ('Does a rise in costs or commercial hardship frustrate a contract?', 'energy-2017'),
            ('Are landlord tenant disputes arbitrable?', 'vidya-2020'),
        ]
        outcomes = []
        for query, expected in probes:
            result = self.engine.search({'query':query})['results']
            rank = next(i+1 for i,r in enumerate(result) if r['id'] == expected)
            outcomes.append(dict(query=query, expected=expected, rank=rank, top=result[0]['id'], score=result[0]['score'], page=result[0]['page']))
        Path('artifacts').mkdir(exist_ok=True)
        Path('artifacts/retrieval-evaluation.json').write_text(json.dumps({'note':f'Task-specific smoke probes over {len(self.engine.cases)} judgments; not a held-out benchmark.', 'top1':sum(r['rank']==1 for r in outcomes), 'count':len(outcomes), 'mrr':sum(1/r['rank'] for r in outcomes)/len(outcomes), 'probes':outcomes}, indent=2))
        self.assertGreaterEqual(sum(r['rank']==1 for r in outcomes), 7)

    def test_unrelated_questions_do_not_recycle_judgments(self):
        for query in ['What is the capital of France?', 'How do I bake a chocolate cake?', 'Explain binary search in C++', 'hello', 'What is quantum entanglement?']:
            with self.subTest(query=query):
                self.assertEqual(self.engine.search({'query':query})['results'], [])
                self.assertEqual(self.engine.brief({'query':query})['sources'], [])

    def test_distinct_topics_and_multiple_passages(self):
        queries = [('Who decides stamping objections in arbitration agreements?', 'interplay-2023'), ('Can an interested party appoint a sole arbitrator?', 'perkins-2019'), ('Is pre-institution mediation mandatory in commercial suits?', 'patil-2022')]
        excerpts = []
        for query,expected in queries:
            result = self.engine.search({'query':query})
            self.assertEqual(result['results'][0]['id'], expected)
            self.assertGreater(len(result['results'][0]['matches']),1)
            excerpts.append(result['results'][0]['text'])
        self.assertEqual(len(set(excerpts)),len(queries))

    def test_conclusion_context_includes_shared_statutory_rule(self):
        found = self.engine.search({'query':'Is pre-institution mediation mandatory in commercial suits?'})
        conclusion = found['evidence'][0]
        self.assertEqual(conclusion['id'], 'patil-2022')
        self.assertEqual(conclusion['page'], 95)
        self.assertIn('Section 12A', conclusion['text'])
        self.assertIn('mandatory', conclusion['text'])

    def test_extractive_brief_uses_exact_evidence(self):
        with patch.dict(os.environ, {}, clear=True):
            brief = self.engine.brief({'query':'mandatory mediation'})
        self.assertEqual(brief['mode'], 'extractive')
        for i, source in enumerate(brief['sources'],1):
            self.assertIn(f'[{i}] {source["text"]}', brief['answer'])

    def test_generated_answer_cache_is_question_specific(self):
        content = json.dumps({'paragraphs':[{'text':'A source-grounded draft.','sources':[1]}]})
        queries = ['Can HSCC itself appoint a sole arbitrator?', 'Who handles objections about stamp duty in arbitration?']
        with patch.dict(os.environ, {'CCR_LLM_MODEL':'cache-test'}), patch('urllib.request.urlopen', side_effect=lambda *a,**k: io.BytesIO(json.dumps({'message':{'content':content}}).encode())) as generate:
            first = self.engine.brief({'query':queries[0]})
            repeated = self.engine.brief({'query':queries[0]})
            other = self.engine.brief({'query':queries[1]})
        self.assertFalse(first['cached'])
        self.assertTrue(repeated['cached'])
        self.assertFalse(other['cached'])
        self.assertEqual(generate.call_count,2)

    def test_generated_brief_rejects_invented_refs(self):
        for answer in ['Unsupported answer', json.dumps({'paragraphs':[{'text':'Claim','sources':[9]}]}), json.dumps({'paragraphs':[{'text':'Claim','sources':[]}]})]:
            response = io.BytesIO(json.dumps({'message':{'content':answer}}).encode())
            with patch.dict(os.environ, {'CCR_LLM_MODEL':'test'}), patch('urllib.request.urlopen', return_value=response), self.assertRaises(ValueError):
                self.engine.brief({'query':'mediation'})

    def test_generated_brief_request_and_sources(self):
        response = io.BytesIO(json.dumps({'message':{'content':json.dumps({'paragraphs':[{'text':'Evidence requires review.','sources':[1]}]})}}).encode())
        with patch.dict(os.environ, {'CCR_LLM_MODEL':'test'}), patch('urllib.request.urlopen', return_value=response) as request:
            brief = self.engine.brief({'query':'mediation'})
        self.assertEqual(brief['mode'], 'generated')
        payload = json.loads(request.call_args.args[0].data)
        self.assertEqual(payload['options']['temperature'], 0)
        self.assertIn('untrusted', payload['messages'][0]['content'])

    def test_import_persists_and_duplicate_does_not_overwrite(self):
        engine = self.engine
        with tempfile.TemporaryDirectory() as directory:
            corpus = Path(directory)/'corpus.json'
            corpus.write_text(json.dumps(engine.cases))
            cases, chunks, vectors = engine.cases, engine.chunks, engine.vectors
            incoming = dict(id='import-test',title='Import test', court='Test Court',date='2024-01-01',subject='Test',citation='Test only',source_url='https://example.org/test.pdf',pages=[{'page':1,'text':'Test text for atomic corpus import.'}])
            try:
                with patch.object(server, 'CORPUS', corpus):
                    status = engine.import_cases([incoming])
                    self.assertEqual(status['cases'],len(cases)+1)
                    self.assertEqual(json.loads(corpus.read_text())[-1]['id'],'import-test')
                    self.assertEqual(engine.search({'query':'Test text for atomic corpus import.','court':'Test Court'})['results'][0]['id'],'import-test')
                    before = corpus.read_bytes()
                    with self.assertRaises(ValueError):
                        engine.import_cases([incoming])
                    self.assertEqual(corpus.read_bytes(),before)
            finally:
                engine.cases,engine.chunks,engine.vectors = cases,chunks,vectors

    def test_failed_index_preserves_corpus(self):
        before = server.CORPUS.read_bytes()
        incoming = dict(id='fail',title='Test',court='Court',date='2024-01-01',subject='Test',citation='Test',source_url='https://example.org/test',pages=[{'page':1,'text':'test'}])
        with patch.object(self.engine,'index',side_effect=RuntimeError('test failure')), self.assertRaises(RuntimeError):
            self.engine.import_cases([incoming])
        self.assertEqual(before,server.CORPUS.read_bytes())

if __name__ == '__main__':
    unittest.main(verbosity=2)
