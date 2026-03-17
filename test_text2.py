from main import extract_text_from_pdf
pdfs = ['KM_C450i26030516020.pdf', 'KM_C450i26030516030.pdf', 'KM_C450i26030516061.pdf']
for pdf in pdfs:
    print(f"--- {pdf} ---")
    text = extract_text_from_pdf(pdf)[0]
    lines = text.split('\n')
    for line in lines[:20]:
        if line.strip():
            print(line)
