"""
correlator.py
Correlaciona nombres de autores/creadores encontrados en metadatos con:
  1. Búsqueda pública en GitHub (API oficial, sin necesidad de scraping)
  2. Generación de links de búsqueda manual (Google/Bing/LinkedIn)

IMPORTANTE — uso ético:
  - Este módulo NO hace scraping ni login automatizado a LinkedIn (violaría sus ToS).
  - Solo construye URLs de búsqueda que un analista humano puede revisar manualmente.
  - Usar únicamente sobre objetivos para los que tengas autorización explícita
    (tu propia organización, un cliente con contrato de pentest, un CTF, etc.)
"""

import time
import requests
from urllib.parse import quote_plus

GITHUB_API = "https://api.github.com/search/users"


def search_github_users(name, token=None, max_results=5):
    """Busca usuarios de GitHub cuyo nombre público coincida con `name`."""
    if not name or not name.strip():
        return []

    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    params = {"q": f'{name} in:name', "per_page": max_results}

    try:
        resp = requests.get(GITHUB_API, headers=headers, params=params, timeout=10)
        if resp.status_code == 403:
            return [{"error": "Rate limit de GitHub alcanzado. Usa un token para más cuota."}]
        resp.raise_for_status()
        items = resp.json().get("items", [])
        candidates = []
        for u in items:
            candidates.append({
                "login": u.get("login"),
                "perfil": u.get("html_url"),
                "score": u.get("score"),
            })
        return candidates
    except requests.RequestException as e:
        return [{"error": str(e)}]


def build_manual_search_links(name, domain=None):
    """Genera URLs de búsqueda manual (no automatizadas) para revisión humana."""
    if not name:
        return {}
    q_name = quote_plus(name)
    links = {
        "linkedin_search": f"https://www.linkedin.com/search/results/people/?keywords={q_name}",
        "google_dork_linkedin": f"https://www.google.com/search?q=site:linkedin.com+\"{q_name}\"" +
                                  (f"+\"{domain}\"" if domain else ""),
        "google_general": f"https://www.google.com/search?q=\"{q_name}\"" +
                            (f"+\"{domain}\"" if domain else ""),
        "github_search_ui": f"https://github.com/search?q={q_name}&type=users",
    }
    return links


def correlate_names(names, domain=None, github_token=None, delay=1.0):
    """
    Recibe una lista (o set) de nombres extraídos de metadatos y devuelve,
    por cada nombre, coincidencias en GitHub + links de verificación manual.
    """
    seen = set()
    results = []
    for name in names:
        if not name or name in seen:
            continue
        seen.add(name)

        gh_matches = search_github_users(name, token=github_token)
        links = build_manual_search_links(name, domain=domain)

        results.append({
            "nombre": name,
            "github_candidatos": gh_matches,
            "links_verificacion_manual": links,
        })
        time.sleep(delay)  # evitar rate-limit agresivo

    return results


_SOFTWARE_KEYWORDS = (
    "adobe", "acrobat", "microsoft", "word", "excel", "powerpoint", "office",
    "libreoffice", "openoffice", "photoshop", "canva", "gimp", "illustrator",
    "indesign", "google docs", "pages", "pdf", "writer", "latex", "tex live",
)


def _looks_like_software(value):
    v = value.lower()
    return any(kw in v for kw in _SOFTWARE_KEYWORDS)


def extract_candidate_names(metadata_records):
    """
    Recorre los registros de extractor.py y junta nombres de PERSONAS únicos.
    Solo usa 'autor' y 'ultimo_editor' (campos que casi siempre son personas);
    'creador'/'productor' se excluyen porque suelen contener el nombre del software
    (ej. 'Adobe Acrobat') y ensuciarían la correlación con falsos positivos.
    """
    names = set()
    fields = ("autor", "ultimo_editor")
    for record in metadata_records:
        for f in fields:
            val = record.get(f)
            if not val or not isinstance(val, str):
                continue
            val = val.strip()
            if val.lower() in ("", "unknown", "none"):
                continue
            if _looks_like_software(val):
                continue
            names.add(val)
    return names
