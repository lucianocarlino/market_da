import pandas as pd
import PyPDF2
from datetime import date

meses = {
    'Jan': 1,
    'Feb': 2,
    'Mar': 3,
    'Apr': 4,
    'May': 5,
    'Jun': 6,
    'Jul': 7,
    'Aug': 8,
    'Sep': 9,
    'Oct': 10,
    'Nov': 11,
    'Dec': 12
}

def leer_pdf(ruta_pdf):
    with open(ruta_pdf, 'rb') as archivo:
        lector = PyPDF2.PdfReader(archivo)
        texto = ""
        for pagina in lector.pages:
            texto += pagina.extract_text()
        return texto
    
coincidence = []

pdf_path = "ggal.pdf"
texto_pdf = leer_pdf(pdf_path).split('\n')
for line in texto_pdf:
    if len(line.split(' ')) == 9:
        if line.split(' ')[-1].replace(',','').isdigit():
            try:
                fecha = date(int(line.split(' ')[2]), meses.get(line.split(' ')[0], 0), int(line.split(' ')[1].replace(',','')))
                coincidence.append([fecha] + line.split(' ')[3:6] + line.split(' ')[7:])
            except Exception as e:
                pass

if coincidence:
    df = pd.DataFrame(coincidence, columns=['Date', 'Open', 'High', 'Low', 'Close', 'Volume'])
    df.to_csv('ggal_data.csv', index=False)
# print(len(texto_pdf[18].split(' ')))