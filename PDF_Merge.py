from pypdf import PdfWriter
import os

def PDFmerge(pdfs, output):
    pdfWriter = PdfWriter()

    for pdf in pdfs:
        pdfWriter.append(pdf) 

    with open(output, 'wb') as f:
        pdfWriter.write(f)

pdfList = []
pdf_folder = 'pdf_files'
all_pdfs = os.listdir(pdf_folder)


for item in all_pdfs:
    if item.endswith('.pdf'):
        full_path = os.path.join(pdf_folder, item)
        pdfList.append(full_path)

PDFmerge(pdfList, 'Final.pdf')
