# Archivos de prueba

Esta carpeta puede usarse para generar rápidamente archivos de prueba con metadatos
y validar que la herramienta funciona antes de correrla contra un objetivo real.

## Generar un PDF de prueba con autor
```python
from pypdf import PdfWriter
w = PdfWriter()
w.add_blank_page(width=200, height=200)
w.add_metadata({"/Author": "Juan Perez", "/Creator": "Adobe Acrobat"})
with open("muestra_prueba/informe.pdf", "wb") as f:
    w.write(f)
```

## Generar un DOCX de prueba con autor
```python
from docx import Document
doc = Document()
doc.add_paragraph("Documento de prueba")
doc.core_properties.author = "Maria Gomez"
doc.core_properties.last_modified_by = "Juan Perez"
doc.save("muestra_prueba/reporte.docx")
```

Luego corré:
```bash
python src/main.py --input examples/muestra_prueba --output output -y
```
