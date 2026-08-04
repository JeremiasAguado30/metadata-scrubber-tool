#!/usr/bin/env python3
"""
Metadata Correlator for OSINT
================================
CLI que:
  1. Extrae metadatos de un lote de PDFs/imágenes/DOCX (extractor.py)
  2. Correlaciona nombres de autores con GitHub + genera links de verificación manual (correlator.py)
  3. Genera un informe JSON + HTML (report.py)

⚠️  USO ÉTICO Y LEGAL
Esta herramienta está pensada para:
  - Auditorías de seguridad autorizadas (pentesting con contrato / alcance definido)
  - Ejercicios de OSINT sobre tu propia organización o laboratorios (CTF, HTB, etc.)
No debe usarse contra objetivos sin autorización explícita. El usuario es responsable
del uso que le dé a esta herramienta.

Uso:
    python main.py --input ./archivos_objetivo --output ./output --domain empresa.com
    python main.py --input ./archivos_objetivo --output ./output --github-token ghp_xxx
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from extractor import scan_directory
from correlator import correlate_names, extract_candidate_names
from report import generate_json_report, generate_html_report


DISCLAIMER = """
==============================================================
  METADATA CORRELATOR FOR OSINT
  Uso exclusivo con autorización explícita del propietario
  de los datos / objetivo. ¿Confirmás que tenés autorización
  para analizar estos archivos? (s/n)
==============================================================
"""


def confirm_authorization(skip_prompt=False):
    if skip_prompt:
        return True
    print(DISCLAIMER)
    resp = input("> ").strip().lower()
    return resp in ("s", "si", "sí", "y", "yes")


def main():
    parser = argparse.ArgumentParser(description="Extractor y correlador de metadatos para OSINT")
    parser.add_argument("--input", "-i", required=True, help="Directorio con los archivos a analizar")
    parser.add_argument("--output", "-o", default="./output", help="Directorio de salida para los informes")
    parser.add_argument("--domain", "-d", default=None, help="Dominio del objetivo (para afinar búsquedas)")
    parser.add_argument("--github-token", default=os.environ.get("GITHUB_TOKEN"),
                         help="Token de GitHub para aumentar el límite de peticiones (opcional)")
    parser.add_argument("--skip-correlation", action="store_true",
                         help="Solo extraer metadatos, sin correlacionar identidades")
    parser.add_argument("-y", "--yes", action="store_true", help="Omitir el prompt de confirmación")
    args = parser.parse_args()

    if not confirm_authorization(skip_prompt=args.yes):
        print("Operación cancelada. Se requiere autorización para continuar.")
        sys.exit(1)

    if not os.path.isdir(args.input):
        print(f"❌ El directorio {args.input} no existe.")
        sys.exit(1)

    os.makedirs(args.output, exist_ok=True)

    print(f"[*] Escaneando metadatos en: {args.input}")
    metadata_records = scan_directory(args.input)
    print(f"[+] {len(metadata_records)} archivos procesados.")

    correlation_records = []
    if not args.skip_correlation:
        names = extract_candidate_names(metadata_records)
        print(f"[*] {len(names)} nombres candidatos encontrados. Correlacionando con GitHub...")
        correlation_records = correlate_names(names, domain=args.domain, github_token=args.github_token)

    json_path = os.path.join(args.output, "informe_osint.json")
    html_path = os.path.join(args.output, "informe_osint.html")

    generate_json_report(metadata_records, correlation_records, json_path)
    generate_html_report(metadata_records, correlation_records, html_path)

    print(f"[✓] Informe JSON: {json_path}")
    print(f"[✓] Informe HTML: {html_path}")


if __name__ == "__main__":
    main()
