# 🔎 Metadata Correlator for OSINT

Herramienta de **OSINT ofensivo/defensivo** que extrae metadatos de documentos (PDF, DOCX, imágenes) y correlaciona los nombres de autores encontrados con **GitHub** (API pública) y links de verificación manual en LinkedIn/Google, para mapear posibles empleados, desarrolladores o colaboradores de un dominio objetivo.

A diferencia de un "metadata scrubber" tradicional (que solo *borra* metadatos), esta herramienta va un paso más allá: **extrae, cruza y correlaciona** identidades — un enfoque de reconocimiento activo típico en fases de *Information Gathering* de un pentest o auditoría de OSINT.

---

## ⚠️ Uso ético y legal — LEER ANTES DE USAR

Esta herramienta debe usarse **únicamente** en:
- Auditorías de seguridad con **autorización explícita y alcance definido** (contrato de pentest).
- Tu propia organización / infraestructura.
- Laboratorios de práctica (CTFs, HackTheBox, TryHackMe, entornos propios).

**No automatiza scraping ni login a LinkedIn** (violaría sus Términos de Servicio). En su lugar, genera URLs de búsqueda para revisión manual por un analista humano — la práctica estándar en OSINT profesional.

El uso de esta herramienta contra objetivos sin autorización puede ser ilegal en tu jurisdicción. El usuario es el único responsable del uso que le dé.

---

## 🧱 Arquitectura

```
metadata-scrubber-tool/
├── src/
│   ├── extractor.py    # Extracción de metadatos (PDF, imágenes EXIF/GPS, DOCX)
│   ├── correlator.py   # Correlación con GitHub API + links de verificación manual
│   ├── report.py       # Generación de informes JSON y HTML
│   └── main.py         # CLI orquestador
├── examples/
│   └── README.md       # Cómo generar archivos de prueba con metadatos
├── output/              # Informes generados (git-ignored)
├── requirements.txt
└── README.md
```

## 📊 Qué metadatos extrae

| Tipo de archivo | Metadatos |
|---|---|
| PDF | Autor, creador, productor, título, fechas, nº de páginas |
| Imagen (JPG/PNG/TIFF) | Software, cámara, fecha de captura, **coordenadas GPS**, autor (Artist tag) |
| DOCX | Autor, último editor, empresa, fechas de creación/modificación |

## 🧩 Qué correlaciona

- Nombres de autores → búsqueda de usuarios en **GitHub** (API pública, sin auth requerida pero recomendado usar token).
- Genera automáticamente:
  - Link de búsqueda en LinkedIn (`linkedin.com/search/results/people/?keywords=...`)
  - Google dork (`site:linkedin.com "Nombre" "dominio.com"`)
  - Búsqueda general en Google
- Cruces adicionales: mismo software usado en varios archivos, mismo autor en múltiples documentos, agrupación de coordenadas GPS.

## 🚀 Instalación

```bash
git clone <tu-repo>
cd metadata-scrubber-tool
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

## ▶️ Uso

```bash
python src/main.py --input ./archivos_objetivo --output ./output --domain empresa.com
```

Opciones:
| Flag | Descripción |
|---|---|
| `--input, -i` | Directorio con los archivos a analizar (recursivo) |
| `--output, -o` | Directorio de salida para los informes (default: `./output`) |
| `--domain, -d` | Dominio del objetivo, para afinar los dorks de búsqueda |
| `--github-token` | Token personal de GitHub (aumenta el rate limit de 10 a 5000 req/h) |
| `--skip-correlation` | Solo extraer metadatos, sin buscar en GitHub |
| `-y, --yes` | Omite el prompt de confirmación de autorización |

Salida: `output/informe_osint.json` y `output/informe_osint.html`

## 🗺️ Roadmap (ideas para siguientes semanas)

- [ ] Soporte para `.xlsx` / `.pptx` (metadatos de Office)
- [ ] Extracción de metadatos de video (ffprobe)
- [ ] Módulo de generación de "org chart" a partir de nombres correlacionados
- [ ] Exportar a Maltego (CSV/graphml) para visualización de grafo
- [ ] Integración opcional con Shodan/theHarvester para pivotar sobre el dominio

## 🎯 Valor para portafolio

Este proyecto demuestra:
- Automatización de reconocimiento (OSINT) en Python
- Manejo de formatos de archivo reales (EXIF, metadatos de Office/PDF)
- Integración con APIs públicas (GitHub)
- Criterio ético: diseño consciente de límites de ToS (no scraping de LinkedIn)
- Generación de reportes profesionales (HTML/JSON) listos para un informe de pentest
