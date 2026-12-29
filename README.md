# HeatMapVer2028 — Inteligência Eleitoral (Juazeiro do Norte & Ceará)

Portal e heatmaps geoespaciais (Leaflet + Voronoi + Tailwind) com dados eleitorais de Juazeiro do Norte e dos 184 municípios do Ceará.

## Preview rápido local (para design)

Na raiz do repositório:

```bash
python -m http.server 8000 --directory outputs
```

Acesse no navegador:
- **Atlas Ceará:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/). A nova interface em outputs/index.html, atlas.js e atlas.css lê os JSON municipais diretamente. O fundo do mapa usa OpenStreetMap e requer internet.
- **Dashboard Juazeiro do Norte (arquivo único):** `http://localhost:8000/dashboard_juazeiro.html`
- **Portal Ceará 184 municípios:** `http://localhost:8000/ce/`

> O portal `/ce/` faz `fetch('./data/${cd}_rich.json')`, por isso precisa ser aberto via servidor HTTP (não `file://`).

## Onde editar o layout / UI

1. **Dashboard Juazeiro do Norte (`outputs/dashboard_juazeiro.html`):**
   - Template HTML/CSS/JS: `scripts/new_template.py`
   - Compilador (injeta dados de `data/juazeiro_eleicoes.db` e Leaflet): `scripts/build_dashboard.py`
   - Recompilar:
     ```bash
     python scripts/build_dashboard.py
     ```

2. **Portal Ceará 184 (`outputs/ce/index.html`):**
   - Template + compilador Scrolltide: `scripts/build_universal_scrolltide.py` (usa `outputs/ce/data/14478_rich.json`, `outputs/ce/data/cities_index.json` e `data/leaflet.min.*`)
   - Compilador macro alternativo: `scripts/build_portal_html.py`
   - Recompilar:
     ```bash
     python scripts/build_universal_scrolltide.py
     ```

## Estrutura incluída

- `outputs/dashboard_juazeiro.html` — Dashboard standalone de Juazeiro do Norte
- `outputs/ce/` — Portal estadual (`index.html`, `catalog.json` e `data/*_rich.json` dos 184 municípios)
- `outputs/*.csv` — Bases consolidadas por bairro, votação 2026 e redutos de vereadores
- `scripts/` — Scripts de ingestão, geração de polígonos Voronoi, templates e deploy
- `data/juazeiro_eleicoes.db` & `data/leaflet.min.*` — Banco SQLite local de Juazeiro e assets do Leaflet
