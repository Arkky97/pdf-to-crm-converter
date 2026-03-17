import fitz
import glob

pdfs = glob.glob('*.pdf')
for pdf in pdfs:
    doc = fitz.open(pdf)
    text = ""
    for page in doc:
        text += page.get_text()
    print(f"{pdf}: {'TEXT-BASED' if text.strip() else 'IMAGE-BASED'}")
