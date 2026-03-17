from pdf2image import convert_from_path
import pytesseract

img = convert_from_path('KM_C450i26030516010.pdf', dpi=300)[0]
text = pytesseract.image_to_string(img, lang='eng+ita', config='--psm 6')
print(text[:1000])
