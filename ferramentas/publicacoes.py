#!/usr/bin/env python3
"""Gera publicacoes.js (lista de publicações do site) a partir de dados/dois.txt.

Para cada DOI busca título, autores, periódico, volume, número, páginas e ano no
Crossref; aplica as correções de dados/extras.json e acrescenta os itens que não
estão no Crossref. O site lê o arquivo gerado (window.PUBS), então funciona também
aberto direto do disco.

Uso:  python3 ferramentas/publicacoes.py
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOIS = RAIZ / "dados" / "dois.txt"
EXTRAS = RAIZ / "dados" / "extras.json"
SAIDA = RAIZ / "publicacoes.js"
CACHE = RAIZ / "dados" / "crossref_cache.json"


def limpa(txt):
    txt = re.sub(r"<[^>]+>", "", html.unescape(html.unescape(txt or "")))
    return re.sub(r"\s+", " ", txt).strip()


def crossref(doi, cache):
    if doi in cache:
        return cache[doi]
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    req = urllib.request.Request(url, headers={"User-Agent": "personal-site-builder/1.0"})
    m = json.load(urllib.request.urlopen(req, timeout=30))["message"]
    cache[doi] = m
    time.sleep(0.2)
    return m


def nome(a):
    """(prenome, sobrenome); passa iniciais grudadas no sobrenome ("C. Domingos") para o prenome."""
    given, family = limpa(a.get("given", "")), limpa(a.get("family", a.get("name", "")))
    m = re.match(r"^((?:[A-Z]\.\s*)+)(\S.*)$", family)
    if m:
        given, family = (given + " " + m.group(1)).strip(), m.group(2)
    return [given, family]


def converte(kind, doi, nota, m):
    data = (m.get("published-print") or m.get("published") or m.get("issued"))["date-parts"][0]
    titulo = limpa((m.get("title") or [""])[0])
    titulo = re.sub(r"\s*:\s*[A-Z]\. [A-Z][a-z]+ et al\.?$", "", titulo)  # sufixo da Springer
    return {
        "kind": kind,
        "note": nota,
        "doi": doi,
        "title": titulo,
        "authors": [nome(a) for a in m.get("author", [])],
        "year": data[0],
        "venue": limpa((m.get("container-title") or [""])[0]),
        "volume": m.get("volume"),
        "issue": m.get("issue"),
        "pages": m.get("page") or m.get("article-number"),
        "publisher": m.get("publisher"),
    }


def main():
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    extras = json.loads(EXTRAS.read_text())
    pubs = []
    for linha in DOIS.read_text().splitlines():
        linha = linha.split("#", 1)[0].strip()
        if not linha:
            continue
        partes = linha.split()
        kind, doi = partes[0], partes[1]
        nota = partes[2] if len(partes) > 2 else ""
        try:
            p = converte(kind, doi, nota, crossref(doi, cache))
        except Exception as erro:  # noqa: BLE001
            sys.exit(f"Falhou no DOI {doi}: {erro}")
        p.update(extras["correcoes"].get(doi, {}))
        pubs.append(p)
        print(f"{p['year']}  {kind:8s} {p['title'][:70]}")
    for item in extras["itens"]:
        pubs.append({"note": "", "volume": None, "issue": None, "pages": None, "publisher": None, **item})
    ordem = {"article": 0, "chapter": 1, "preprint": 2, "abstract": 3}
    primeiro = lambda p: 0 if p["authors"] and p["authors"][0][1].lower().startswith("carit") else 1  # noqa: E731
    pubs.sort(key=lambda p: (-int(p["year"]), ordem[p["kind"]], p.get("note", ""), primeiro(p), p["title"]))
    CACHE.write_text(json.dumps(cache, ensure_ascii=False))
    SAIDA.write_text("// Gerado por ferramentas/publicacoes.py a partir de dados/dois.txt. Não editar à mão.\n"
                     "window.PUBS = " + json.dumps(pubs, ensure_ascii=False, indent=1) + ";\n")
    print(f"\n{len(pubs)} publicações gravadas em {SAIDA.name}")


if __name__ == "__main__":
    main()
