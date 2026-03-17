from pdf2image import convert_from_path
import pytesseract

images = convert_from_path('KM_C450i26030516010.pdf', dpi=300)
for i, img in enumerate(images[:1]):
    print(f"--- Page {i+1} ---")
    text = pytesseract.image_to_string(img, lang='eng+ita')
    print(text[:1000])
