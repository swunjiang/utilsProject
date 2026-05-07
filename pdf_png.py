import fitz
def pdfTopng(filename:str)->list:
    doc = fitz.open(filename)
    res = []
    for count, page in enumerate(doc):
        pixmap = page.get_pixmap()
        # pixmap.save(f"{count}.png")
        res.append(pixmap)
    return res

re = pdfTopng("001.pdf")
print(re)