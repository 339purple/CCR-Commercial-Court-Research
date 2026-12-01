"""Append public Supreme Court judgments without replacing the existing corpus."""
import io
import json
import urllib.request
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [
 dict(id='energy-2017', title='Energy Watchdog v. Central Electricity Regulatory Commission',date='2017-04-11',subject='Contract law',citation='Civil Appeal Nos. 5399–5400 of 2016',source_url='https://legal-aware-production-docs.s3.us-east-2.amazonaws.com/1f3b52a4-279c-418f-abe3-5c072b85c69a-60_Energy_Watchdog_vs_Central_Electricity_Regulatory_Commission_and_Ors._Etc..pdf'),
 dict(id='vidya-2020', title='Vidya Drolia v. Durga Trading Corporation',date='2020-12-14',subject='Arbitrability',citation='Civil Appeal No. 2402 of 2019',source_url='https://api.sci.gov.in/supremecourt/2018/26779/26779_2018_32_1501_25180_Judgement_14-Dec-2020.pdf'),
]

def main():
 target=ROOT/'data/corpus.json'
 cases=json.loads(target.read_text())
 for source in SOURCES:
  if any(c['id']==source['id'] for c in cases): continue
  with urllib.request.urlopen(source['source_url'],timeout=60) as response: content=response.read(15_000_001)
  if len(content)>15_000_000 or not content.startswith(b'%PDF'): raise ValueError('Invalid source PDF')
  pages=[{'page':i+1,'text':p.extract_text() or ''} for i,p in enumerate(PdfReader(io.BytesIO(content)).pages)]
  pages=[p for p in pages if p['text'].strip()]
  if sum(len(p['text']) for p in pages)<500: raise ValueError('No usable text')
  cases.append({**source,'court':'Supreme Court of India','pages':pages})
  print(source['id'],len(pages),'pages',flush=True)
 assert len({c['id'] for c in cases}) == len(cases), 'Duplicate judgment IDs'
 assert all(c['pages'] and c['source_url'].startswith('https://') for c in cases), 'Invalid source record'
 temp=target.with_suffix('.tmp');temp.write_text(json.dumps(cases,ensure_ascii=False,indent=2));temp.replace(target)

if __name__=='__main__': main()
