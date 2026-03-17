import pdf2image
import pytesseract
import cv2
import numpy as np
import pandas as pd

def test_data(pdf_path):
    images = pdf2image.convert_from_path(pdf_path, dpi=300)
    img = images[0]
    open_cv_image = np.array(img)
    open_cv_image = open_cv_image[:, :, ::-1].copy()
    gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)

    # Do not try to rotate based on OSD, sometimes it's wrong or we want to test without it
    # Since in the PSM 1 test, it got the right words, let's just use PSM 1 or 6 without rotation.
    text = pytesseract.image_to_string(gray, lang='ita+eng', config='--psm 1')
    print(f"--- {pdf_path} ---")
    print(text[:500])

test_data('KM_C450i26030516020.pdf')
test_data('KM_C450i26030516030.pdf')
