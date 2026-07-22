from PyPDF2 import PdfReader
import glob, os

pdf_paths = glob.glob(os.path.join(os.path.dirname(__file__), '*.pdf'))
written = []
for p in pdf_paths:
    reader = PdfReader(p)
    texts = []
    for page in reader.pages:
        try:
            txt = page.extract_text()
        except Exception:
            txt = None
        if txt:
            texts.append(txt)
    out_name = os.path.splitext(os.path.basename(p))[0] + '.txt'
    out_path = os.path.join(os.path.dirname(__file__), out_name)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(texts))
    written.append(out_path)

print('wrote', written)
