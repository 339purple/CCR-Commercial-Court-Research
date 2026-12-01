"""Download a bounded starter corpus from the Supreme Court's public PDFs."""
import io
import json
import urllib.request
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [
    dict(id='patil-2022', title='Patil Automation Pvt. Ltd. v. Rakheja Engineers Pvt. Ltd.', date='2022-08-17', subject='Commercial procedure', citation='Civil Appeal Nos. 5333–5334 of 2022', source_url='https://api.sci.gov.in/supremecourt/2021/21877/21877_2021_7_1501_37324_Judgement_17-Aug-2022.pdf'),
    dict(id='interplay-2023', title='In Re: Interplay between Arbitration Agreements and the Indian Stamp Act', date='2023-12-13', subject='Arbitration', citation='2023 INSC 1066', source_url='https://api.sci.gov.in/supremecourt/2022/40099/40099_2022_1_1501_49105_Judgement_13-Dec-2023.pdf'),
    dict(id='perkins-2019', title='Perkins Eastman Architects DPC v. HSCC (India) Ltd.', date='2019-11-26', subject='Arbitration', citation='Arbitration Application No. 32 of 2019', source_url='https://api.sci.gov.in/supremecourt/2019/27558/27558_2019_6_1501_18525_Judgement_26-Nov-2019.pdf'),
]

def main():
    if (ROOT / 'data/corpus.json').exists():
        raise SystemExit('Corpus already exists. Seed skipped to preserve imported judgments.')
    cases = []
    for source in SOURCES:
        request = urllib.request.Request(source['source_url'], headers={'User-Agent': 'CCR-Research/1.0'})
        with urllib.request.urlopen(request, timeout=60) as response:
            content = response.read(15_000_001)
        if len(content) > 15_000_000 or not content.startswith(b'%PDF'):
            raise ValueError('Invalid PDF response')
        pages = [{'page': i + 1, 'text': page.extract_text() or ''} for i, page in enumerate(PdfReader(io.BytesIO(content)).pages)]
        if sum(len(p['text']) for p in pages) < 500:
            raise ValueError('No usable judgment text')
        cases.append({**source, 'court': 'Supreme Court of India', 'pages': pages})
        print(source['id'], len(pages), 'pages', flush=True)
    target = ROOT / 'data/corpus.json'
    temporary = target.with_suffix('.tmp')
    temporary.write_text(json.dumps(cases, ensure_ascii=False, indent=2))
    temporary.replace(target)

if __name__ == '__main__':
    main()
