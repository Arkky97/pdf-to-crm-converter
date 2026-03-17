from pdf2image import convert_from_path
import pytesseract
import cv2
import numpy as np
import os

def test_ocr(pdf_path):
    images = convert_from_path(pdf_path, dpi=300)
    for i, img in enumerate(images[:1]):
        gray = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2GRAY)
        text = pytesseract.image_to_string(gray, lang='ita+eng', config='--psm 1')
        print(f"--- {pdf_path} Page {i+1} PSM 1 ---")
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        for line in lines[:10]:
            print(line)

test_ocr('KM_C450i26030516020.pdf')
test_ocr('KM_C450i26030516030.pdf')
test_ocr('KM_C450i26030516040.pdf')
test_ocr('KM_C450i26030516050.pdf')
test_ocr('KM_C450i26030516000.pdf')
