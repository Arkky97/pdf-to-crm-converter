import glob
from main import extract_text_from_pdf, classify_pdf

pdfs = glob.glob('KM*.pdf')
for pdf in pdfs:
    text = extract_text_from_pdf(pdf)
    klass = classify_pdf(text)
    print(f"{pdf} -> {klass}")
