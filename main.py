import argparse
import os
import sys
import pdf2image
import pytesseract
import cv2
import numpy as np
import re
import csv
import glob

def extract_text_from_pdf(pdf_path):
    images = pdf2image.convert_from_path(pdf_path, dpi=300)
    text_content = []

    for img in images:
        open_cv_image = np.array(img)
        open_cv_image = open_cv_image[:, :, ::-1].copy()
        gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)

        text = pytesseract.image_to_string(gray, lang='ita+eng', config='--psm 1')
        text_content.append(text)

    return text_content

def classify_pdf(text_content):
    full_text = " ".join(text_content).replace('\n', ' ').replace('  ', ' ').lower()

    if "nome cognome" in full_text and ("organizzazione" in full_text or "istituzione" in full_text):
        return 'rubrica_contatti'
    if "nome azienda" in full_text and "indirizzo" in full_text and "cap" in full_text:
        return 'aziende_plastiche'
    if "societ" in full_text and "indirizzo" in full_text and "telefono" in full_text and "e-mail" in full_text:
        return 'aziende_vini'
    if "società" in full_text and "indirizzo" in full_text and "telefono" in full_text:
        return 'aziende_vini'
    if "soave - valpolicella" in full_text or "vinicole" in full_text or "cantina di soave" in full_text:
        return 'aziende_vini'
    if "attività" in full_text and ("azienda" in full_text or "in carico a" in full_text):
        return 'attivita_crm'
    if "attivita" in full_text and ("azienda" in full_text or "in carico a" in full_text):
        return 'attivita_crm'

    if "azienda" in full_text and ("descrizione societ" in full_text or "descrizione societa" in full_text or "prov." in full_text):
        return 'aziende_friuli'

    if "friultrasporti" in full_text or "sider engineering" in full_text:
         return 'aziende_friuli'

    if "zago spurghi" in full_text or "venezia distribuzione" in full_text:
         return 'aziende_venezia'

    if "azienda" in full_text and ("citt" in full_text or "venezia" in full_text) and "telefono" not in full_text and "prov" not in full_text:
         return 'aziende_venezia'

    return 'generic'

def normalize_cap(cap):
    if not cap:
        return ""
    cap_str = str(cap).strip()
    cap_str = re.sub(r'\D', '', cap_str)
    if not cap_str:
         return ""
    return cap_str.zfill(5)

def clean_val(val):
    if not val:
        return ""
    return str(val).strip().replace('\n', ' ').replace('\r', '').replace(';', ',')

def parse_rubrica_contatti(text_content, filename):
    records = []
    for text in text_content:
        lines = text.split('\n')
        current_record = {}
        for line in lines:
            line = line.strip()
            if not line:
                continue

            if '@' in line:
                 current_record['email'] = line.split(' ')[-1]
                 name_part = line.replace(current_record['email'], '').strip()
                 if name_part and 'nome_contatto' not in current_record:
                     current_record['nome_contatto'] = name_part
            elif re.search(r'\b\d{9,11}\b', line):
                 phones = re.findall(r'\b\d{9,11}\b', line)
                 if phones:
                     current_record['telefono'] = phones[0]
            elif len(line) > 3 and 'nome_contatto' not in current_record and not 'organizzazione' in line.lower():
                 current_record['nome_contatto'] = line
            else:
                 if 'note' not in current_record:
                     current_record['note'] = line
                 else:
                     current_record['note'] += " | " + line

            if 'email' in current_record or 'telefono' in current_record:
                 records.append({
                     'ragione_sociale': clean_val(current_record.get('organizzazione', '')),
                     'nome_contatto': clean_val(current_record.get('nome_contatto', '')),
                     'email': clean_val(current_record.get('email', '')),
                     'telefono': clean_val(current_record.get('telefono', '')),
                     'indirizzo': clean_val(current_record.get('indirizzo', '')),
                     'cap': normalize_cap(current_record.get('cap', '')),
                     'citta': clean_val(current_record.get('citta', '')),
                     'provincia': clean_val(current_record.get('provincia', '')),
                     'settore': clean_val(current_record.get('settore', '')),
                     'note': clean_val(current_record.get('note', '')),
                     'file_origine': filename
                 })
                 current_record = {}
    return records

def parse_aziende_plastiche(text_content, filename):
    records = []
    for text in text_content:
        lines = text.split('\n')
        for line in lines:
            if "Nome Azienda" in line or len(line.strip()) < 5:
                continue
            records.append({
                'ragione_sociale': clean_val(line),
                'nome_contatto': '',
                'email': '',
                'telefono': '',
                'indirizzo': '',
                'cap': '',
                'citta': '',
                'provincia': '',
                'settore': '',
                'note': '',
                'file_origine': filename
            })
    return records

def parse_aziende_friuli(text_content, filename):
    records = []
    for text in text_content:
        lines = text.split('\n')
        for line in lines:
            if "Azienda" in line or len(line.strip()) < 5:
                continue
            records.append({
                'ragione_sociale': clean_val(line),
                'nome_contatto': '',
                'email': '',
                'telefono': '',
                'indirizzo': '',
                'cap': '',
                'citta': '',
                'provincia': '',
                'settore': '',
                'note': '',
                'file_origine': filename
            })
    return records

def parse_aziende_venezia(text_content, filename):
    records = []
    for text in text_content:
        lines = text.split('\n')
        for line in lines:
            if "Azienda" in line or len(line.strip()) < 5:
                continue
            records.append({
                'ragione_sociale': clean_val(line),
                'nome_contatto': '',
                'email': '',
                'telefono': '',
                'indirizzo': '',
                'cap': '',
                'citta': '',
                'provincia': '',
                'settore': '',
                'note': '',
                'file_origine': filename
            })
    return records

def parse_aziende_vini(text_content, filename):
    records = []
    for text in text_content:
        lines = text.split('\n')
        for line in lines:
            if "Societ" in line or len(line.strip()) < 5:
                continue
            records.append({
                'ragione_sociale': clean_val(line),
                'nome_contatto': '',
                'email': '',
                'telefono': '',
                'indirizzo': '',
                'cap': '',
                'citta': '',
                'provincia': '',
                'settore': '',
                'note': '',
                'file_origine': filename
            })
    return records

def parse_attivita_crm(text_content, filename):
    records = []
    for text in text_content:
        lines = text.split('\n')
        for line in lines:
            if "Attivit" in line or len(line.strip()) < 5:
                continue
            records.append({
                'ragione_sociale': clean_val(line),
                'data': '',
                'tipo_attivita': '',
                'in_carico_a': '',
                'descrizione': '',
                'note': '',
                'file_origine': filename
            })
    return records

def parse_generic(text_content, filename):
    records = []
    for text in text_content:
        lines = text.split('\n')
        for line in lines:
            line = clean_val(line)
            if not line:
                continue
            records.append({
                'ragione_sociale': line[:50],
                'nome_contatto': '',
                'email': '',
                'telefono': '',
                'indirizzo': '',
                'cap': '',
                'citta': '',
                'provincia': '',
                'settore': '',
                'note': line[50:],
                'file_origine': filename
            })
    return records

def generate_csv(data, output_file, fieldnames):
    with open(output_file, mode='w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=';')
        writer.writeheader()
        writer.writerows(data)

def run_conversion(input_dir, output_dir):
    log_file = os.path.join(output_dir, 'conversion.log')
    pdf_files = glob.glob(os.path.join(input_dir, '*.pdf'))

    contatti_records = []
    attivita_records = []

    contatti_fields = [
        'ragione_sociale', 'nome_contatto', 'email', 'telefono',
        'indirizzo', 'cap', 'citta', 'provincia', 'settore', 'note', 'file_origine'
    ]
    attivita_fields = [
        'ragione_sociale', 'data', 'tipo_attivita', 'in_carico_a',
        'descrizione', 'note', 'file_origine'
    ]

    with open(log_file, 'a', encoding='utf-8') as lf:
        for pdf in pdf_files:
            filename = os.path.basename(pdf)
            try:
                text_content = extract_text_from_pdf(pdf)
                format_type = classify_pdf(text_content)

                records = []
                if format_type == 'rubrica_contatti':
                    records = parse_rubrica_contatti(text_content, filename)
                elif format_type == 'aziende_plastiche':
                    records = parse_aziende_plastiche(text_content, filename)
                elif format_type == 'aziende_friuli':
                    records = parse_aziende_friuli(text_content, filename)
                elif format_type == 'aziende_venezia':
                    records = parse_aziende_venezia(text_content, filename)
                elif format_type == 'aziende_vini':
                    records = parse_aziende_vini(text_content, filename)
                elif format_type == 'attivita_crm':
                    records = parse_attivita_crm(text_content, filename)
                else:
                    records = parse_generic(text_content, filename)

                if format_type == 'attivita_crm':
                    attivita_records.extend(records)
                else:
                    contatti_records.extend(records)

                lf.write(f"[OK] {filename} -> {format_type} -> {len(records)} righe estratte\n")
                print(f"[OK] {filename} -> {format_type} -> {len(records)} righe estratte")

            except Exception as e:
                lf.write(f"[ERROR] {filename} -> Errore: {str(e)}\n")
                print(f"[ERROR] {filename} -> Errore: {str(e)}")

    if contatti_records:
        generate_csv(contatti_records, os.path.join(output_dir, 'contatti.csv'), contatti_fields)

    if attivita_records:
        generate_csv(attivita_records, os.path.join(output_dir, 'attivita.csv'), attivita_fields)


def main():
    parser = argparse.ArgumentParser(description='PDF to CRM Converter')
    parser.add_argument('--input', type=str, required=True, help='Input directory containing PDFs')
    parser.add_argument('--output', type=str, required=True, help='Output directory for CSVs and logs')
    args = parser.parse_args()

    input_dir = args.input
    output_dir = args.output

    os.makedirs(output_dir, exist_ok=True)
    log_file = os.path.join(output_dir, 'conversion.log')

    with open(log_file, 'w', encoding='utf-8') as f:
        f.write("Starting conversion process...\n")

    print(f"Input dir: {input_dir}, Output dir: {output_dir}")
    run_conversion(input_dir, output_dir)

if __name__ == '__main__':
    main()
