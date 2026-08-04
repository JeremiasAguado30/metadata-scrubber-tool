#!/usr/bin/env python3
"""
Genera archivos de muestra con metadatos para probar MetaCorrelator.
"""
import os
from fpdf import FPDF
from PIL import Image, ExifTags
from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
import datetime
import piexif  # pip install piexif
import random

OUTPUT_DIR = "muestras"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---- PDF con metadatos ----
class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_author("María García")
        self.set_creator("Adobe InDesign CC 2019")
        self.set_title("Informe de Marketing 2025")
        self.set_subject("Estrategia digital")
        self.set_keywords("marketing, digital, 2025")

pdf = PDF()
pdf.add_page()
pdf.set_font("Arial", size=12)
pdf.cell(200, 10, txt="Documento de muestra con metadatos", ln=1, align='C')
pdf.output(os.path.join(OUTPUT_DIR, "informe_marketing.pdf"))
print("[✓] PDF creado con autor: María García, software: Adobe InDesign CC 2019")

# ---- Imagen JPEG con GPS y EXIF ----
img = Image.new('RGB', (200, 100), color='red')
exif_dict = {
    "0th": {
        piexif.ImageIFD.Make: "Canon",
        piexif.ImageIFD.Model: "EOS 5D Mark IV",
        piexif.ImageIFD.Software: "Adobe Photoshop 2023",
        piexif.ImageIFD.Artist: "Carlos López"
    },
    "Exif": {
        piexif.ExifIFD.DateTimeOriginal: "2024:11:15 10:30:00",
    },
    "GPS": {
        piexif.GPSIFD.GPSLatitudeRef: "S",
        piexif.GPSIFD.GPSLatitude: ((34, 1), (36, 1), (0, 1)),  # -34.6037
        piexif.GPSIFD.GPSLongitudeRef: "W",
        piexif.GPSIFD.GPSLongitude: ((58, 1), (22, 1), (0, 1)),  # -58.3816
    }
}
exif_bytes = piexif.dump(exif_dict)
img.save(os.path.join(OUTPUT_DIR, "foto_bsas.jpg"), exif=exif_bytes)
print("[✓] Imagen creada con artista: Carlos López, GPS: Buenos Aires")

# ---- Documento Word con metadatos ----
doc = Document()
doc.core_properties.author = "Lucía Fernández"
doc.core_properties.last_modified_by = "Lucía Fernández"
doc.core_properties.created = datetime.datetime(2025, 2, 10, 14, 0)
doc.core_properties.modified = datetime.datetime(2025, 3, 1, 9, 30)
doc.core_properties.title = "Propuesta Comercial"
doc.core_properties.subject = "Proyecto Solar"
doc.add_paragraph("Contenido de ejemplo.")
doc.save(os.path.join(OUTPUT_DIR, "propuesta.docx"))
print("[✓] DOCX creado con autor: Lucía Fernández")

