"""
extractor.py
Extrae metadatos de PDFs, imágenes y documentos DOCX dentro de un directorio.

Metadatos extraídos:
  - Autor(es) / creador
  - Software usado para crear/editar el archivo
  - Fechas de creación / modificación
  - Coordenadas GPS (EXIF, si están presentes en imágenes)
  - Rutas internas / usuarios del sistema (a veces presentes en PDFs)

Uso:
    from extractor import scan_directory
    resultados = scan_directory("/ruta/a/archivos")
"""

import os
from datetime import datetime

# --- Extractores individuales -----------------------------------------

def extract_pdf_metadata(filepath):
    from pypdf import PdfReader
    data = {"tipo": "pdf", "archivo": filepath}
    try:
        reader = PdfReader(filepath)
        info = reader.metadata or {}
        data["autor"] = info.get("/Author")
        data["creador"] = info.get("/Creator")
        data["productor"] = info.get("/Producer")
        data["titulo"] = info.get("/Title")
        data["fecha_creacion"] = str(info.get("/CreationDate")) if info.get("/CreationDate") else None
        data["fecha_modificacion"] = str(info.get("/ModDate")) if info.get("/ModDate") else None
        data["num_paginas"] = len(reader.pages)
    except Exception as e:
        data["error"] = str(e)
    return data


def _convert_gps(value, ref):
    """Convierte coordenadas EXIF (grados/min/seg) a decimal."""
    try:
        d, m, s = value
        decimal = float(d) + float(m) / 60 + float(s) / 3600
        if ref in ("S", "W"):
            decimal = -decimal
        return round(decimal, 6)
    except Exception:
        return None


def extract_image_metadata(filepath):
    from PIL import Image
    from PIL.ExifTags import TAGS, GPSTAGS

    data = {"tipo": "imagen", "archivo": filepath}
    try:
        img = Image.open(filepath)
        data["formato"] = img.format
        data["dimensiones"] = img.size
        exif = img._getexif() if hasattr(img, "_getexif") else None

        if not exif:
            return data

        exif_readable = {TAGS.get(k, k): v for k, v in exif.items()}

        data["software"] = exif_readable.get("Software")
        data["fecha_captura"] = exif_readable.get("DateTimeOriginal") or exif_readable.get("DateTime")
        data["camara_marca"] = exif_readable.get("Make")
        data["camara_modelo"] = exif_readable.get("Model")
        data["autor"] = exif_readable.get("Artist")

        gps_info = exif_readable.get("GPSInfo")
        if gps_info:
            gps = {GPSTAGS.get(k, k): v for k, v in gps_info.items()}
            lat = gps.get("GPSLatitude")
            lat_ref = gps.get("GPSLatitudeRef")
            lon = gps.get("GPSLongitude")
            lon_ref = gps.get("GPSLongitudeRef")
            if lat and lon:
                data["gps_lat"] = _convert_gps(lat, lat_ref)
                data["gps_lon"] = _convert_gps(lon, lon_ref)

    except Exception as e:
        data["error"] = str(e)
    return data


def extract_docx_metadata(filepath):
    from docx import Document
    data = {"tipo": "docx", "archivo": filepath}
    try:
        doc = Document(filepath)
        props = doc.core_properties
        data["autor"] = props.author
        data["ultimo_editor"] = props.last_modified_by
        data["creado"] = str(props.created) if props.created else None
        data["modificado"] = str(props.modified) if props.modified else None
        data["titulo"] = props.title
        data["empresa"] = getattr(props, "company", None)
    except Exception as e:
        data["error"] = str(e)
    return data


# --- Escaneo de directorio ----------------------------------------------

EXT_MAP = {
    ".pdf": extract_pdf_metadata,
    ".jpg": extract_image_metadata,
    ".jpeg": extract_image_metadata,
    ".png": extract_image_metadata,
    ".tif": extract_image_metadata,
    ".tiff": extract_image_metadata,
    ".docx": extract_docx_metadata,
}


def scan_directory(root_dir):
    """Recorre recursivamente root_dir y extrae metadatos de cada archivo soportado."""
    results = []
    for dirpath, _, filenames in os.walk(root_dir):
        for fname in filenames:
            ext = os.path.splitext(fname)[1].lower()
            handler = EXT_MAP.get(ext)
            if handler:
                full_path = os.path.join(dirpath, fname)
                results.append(handler(full_path))
    return results


if __name__ == "__main__":
    import sys, json
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    print(json.dumps(scan_directory(target), indent=2, default=str, ensure_ascii=False))
