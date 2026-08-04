"""
report.py
Genera informes finales (JSON y HTML) combinando:
  - Metadatos extraídos (extractor.py)
  - Correlaciones de identidad (correlator.py)
  - Cruces útiles: mismo software en varios archivos, coordenadas GPS agrupadas, etc.
"""

import json
import os
from collections import Counter, defaultdict
from datetime import datetime


def build_cross_references(metadata_records):
    """Busca patrones repetidos: mismo software, mismo autor, coordenadas GPS."""
    software_counter = Counter()
    author_files = defaultdict(list)
    gps_points = []

    for r in metadata_records:
        soft = r.get("software") or r.get("creador") or r.get("productor")
        if soft:
            software_counter[soft] += 1

        autor = r.get("autor")
        if autor:
            author_files[autor].append(r.get("archivo"))

        if r.get("gps_lat") and r.get("gps_lon"):
            gps_points.append({
                "archivo": r.get("archivo"),
                "lat": r["gps_lat"],
                "lon": r["gps_lon"],
            })

    return {
        "software_mas_usado": software_counter.most_common(10),
        "autores_con_multiples_archivos": {k: v for k, v in author_files.items() if len(v) > 1},
        "coordenadas_gps_encontradas": gps_points,
    }


def generate_json_report(metadata_records, correlation_records, output_path):
    report = {
        "generado": datetime.utcnow().isoformat() + "Z",
        "total_archivos_analizados": len(metadata_records),
        "metadatos": metadata_records,
        "correlaciones": correlation_records,
        "cruces": build_cross_references(metadata_records),
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)
    return output_path


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>Informe OSINT - Metadata Correlator</title>
<style>
  body {{ font-family: -apple-system, Arial, sans-serif; background:#0f1117; color:#e6e6e6; margin:0; padding:2rem; }}
  h1 {{ color:#ff6b6b; }}
  h2 {{ color:#4ecdc4; border-bottom:1px solid #333; padding-bottom:6px; margin-top:2.5rem; }}
  table {{ border-collapse:collapse; width:100%; margin-top:1rem; }}
  th, td {{ border:1px solid #333; padding:8px 10px; font-size:0.9rem; text-align:left; vertical-align:top; }}
  th {{ background:#1c1f2b; color:#4ecdc4; }}
  tr:nth-child(even) {{ background:#161821; }}
  a {{ color:#ffd166; text-decoration:none; }}
  a:hover {{ text-decoration:underline; }}
  .badge {{ display:inline-block; background:#2b2f3a; padding:2px 8px; border-radius:6px; margin:2px; font-size:0.8rem; }}
  .warn {{ background:#332211; border-left:4px solid #ffb703; padding:1rem; margin-bottom:2rem; }}
  code {{ background:#1c1f2b; padding:2px 6px; border-radius:4px; }}
</style>
</head>
<body>
<h1>🔎 Informe OSINT — Metadata Correlator</h1>
<p>Generado: {generado}</p>

<div class="warn">
  ⚠️ Uso exclusivamente autorizado: este informe fue generado con fines de auditoría de seguridad
  y OSINT defensivo/ofensivo sobre activos para los cuales existe autorización explícita.
</div>

<h2>📄 Metadatos extraídos ({total_archivos} archivos)</h2>
<table>
<tr><th>Archivo</th><th>Tipo</th><th>Autor</th><th>Software</th><th>Fecha</th><th>GPS</th></tr>
{filas_metadatos}
</table>

<h2>🧩 Cruces relevantes</h2>
<p><strong>Software más usado:</strong></p>
<p>{software_badges}</p>

<p><strong>Autores presentes en múltiples archivos (posible empleado recurrente):</strong></p>
{autores_multi}

<h2>🕵️ Correlación de identidades</h2>
{tabla_correlacion}

</body>
</html>
"""


def _fila_metadato(r):
    fecha = r.get("fecha_creacion") or r.get("fecha_captura") or r.get("creado") or "-"
    gps = f"{r.get('gps_lat')}, {r.get('gps_lon')}" if r.get("gps_lat") else "-"
    return (f"<tr><td>{r.get('archivo','-')}</td><td>{r.get('tipo','-')}</td>"
            f"<td>{r.get('autor') or '-'}</td><td>{r.get('software') or r.get('creador') or '-'}</td>"
            f"<td>{fecha}</td><td>{gps}</td></tr>")


def _tabla_correlacion(correlation_records):
    if not correlation_records:
        return "<p>No se encontraron nombres para correlacionar.</p>"
    rows = []
    for c in correlation_records:
        gh = c.get("github_candidatos", [])
        gh_html = "<br>".join(
            f'<a href="{g.get("perfil")}" target="_blank">{g.get("login")}</a>'
            for g in gh if g.get("perfil")
        ) or "-"
        links = c.get("links_verificacion_manual", {})
        links_html = "<br>".join(
            f'<a href="{url}" target="_blank">{label.replace("_"," ").title()}</a>'
            for label, url in links.items()
        )
        rows.append(f"<tr><td>{c['nombre']}</td><td>{gh_html}</td><td>{links_html}</td></tr>")
    table = ("<table><tr><th>Nombre</th><th>Candidatos GitHub</th>"
              "<th>Links de verificación manual</th></tr>" + "".join(rows) + "</table>")
    return table


def generate_html_report(metadata_records, correlation_records, output_path):
    filas = "\n".join(_fila_metadato(r) for r in metadata_records)
    cruces = build_cross_references(metadata_records)
    software_badges = " ".join(
        f'<span class="badge">{s} ({n})</span>' for s, n in cruces["software_mas_usado"]
    ) or "Ninguno detectado"

    autores_multi = "<ul>" + "".join(
        f"<li><strong>{a}</strong>: {len(files)} archivos</li>"
        for a, files in cruces["autores_con_multiples_archivos"].items()
    ) + "</ul>" if cruces["autores_con_multiples_archivos"] else "<p>Ninguno detectado.</p>"

    html = HTML_TEMPLATE.format(
        generado=datetime.utcnow().isoformat() + "Z",
        total_archivos=len(metadata_records),
        filas_metadatos=filas,
        software_badges=software_badges,
        autores_multi=autores_multi,
        tabla_correlacion=_tabla_correlacion(correlation_records),
    )

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    return output_path
