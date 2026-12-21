# -*- coding: utf-8 -*-
"""
Gera o dataset consolidado macro estadual do Ceará (ceara_macro.json)
Total de Eleitores (6.9M), 184 Municípios no mapa, Prefeituras por Partido e Eleições 2026
"""
import os
import json
import time
import duckdb

DB_PATH = "data/ceara_eleicoes.duckdb"
OUTPUT_MACRO = "outputs/ce/data/ceara_macro.json"
CATALOG_PATH = "outputs/ce/catalog.json"

PARTY_COLORS = {
    'PSB': '#f59e0b',
    'PT': '#ef4444',
    'PSD': '#3b82f6',
    'PP': '#0284c7',
    'REPUBLICANOS': '#10b981',
    'MDB': '#14b8a6',
    'PRD': '#8b5cf6',
    'PDT': '#eab308',
    'UNIÃO': '#06b6d4',
    'PSDB': '#38bdf8',
    'PODE': '#6366f1',
    'PL': '#22c55e',
    'SOLIDARIEDADE': '#f97316'
}

PARTY_MAP = {
    10: 'REPUBLICANOS', 11: 'PP', 12: 'PDT', 13: 'PT', 14: 'MISSÃO',
    15: 'MDB', 16: 'PSTU', 18: 'REDE', 20: 'PODE', 21: 'PCB',
    22: 'PL', 23: 'CIDADANIA', 25: 'PRD', 27: 'DC', 28: 'PRTB',
    29: 'PCO', 30: 'NOVO', 33: 'MOBILIZA', 35: 'PMB', 36: 'AGIR',
    40: 'PSB', 43: 'PV', 44: 'UNIÃO', 45: 'PSDB', 50: 'PSOL',
    55: 'PSD', 65: 'PCdoB', 70: 'AVANTE', 77: 'SOLIDARIEDADE', 80: 'UP'
}

def build_macro():
    print("[*] Extraindo dados estaduais consolidados do Ceará...")
    t0 = time.time()
    con = duckdb.connect(DB_PATH)

    # 1. Totais
    tot = con.execute("""
        SELECT 
            SUM(qt_eleitores) as eleitores,
            COUNT(DISTINCT cd_municipio) as cidades,
            COUNT(DISTINCT nr_local_votacao) as locais,
            COUNT(DISTINCT nr_secao) as secoes
        FROM locais_ce;
    """).fetchone()

    # 2. Ranking de Prefeituras por Partido
    partidos_raw = con.execute("""
        WITH pref_muni AS (
            SELECT 
                v.cd_municipio,
                v.nr_votavel,
                SUM(v.qt_votos) as votos,
                ROW_NUMBER() OVER(PARTITION BY v.cd_municipio ORDER BY SUM(v.qt_votos) DESC) as rk
            FROM votacao_2024 v
            WHERE v.ds_cargo = 'Prefeito'
            GROUP BY v.cd_municipio, v.nr_votavel
        )
        SELECT 
            COALESCE(c.sg_partido, 'OUTROS') as partido,
            COUNT(*) as prefeituras,
            SUM(p.votos) as total_votos
        FROM pref_muni p
        LEFT JOIN candidatos_2024 c 
            ON CAST(p.cd_municipio AS INT) = c.cd_municipio 
            AND p.nr_votavel = c.nr_candidato 
            AND c.ds_cargo = 'PREFEITO'
        WHERE p.rk = 1
        GROUP BY partido
        ORDER BY prefeituras DESC;
    """).fetchall()

    partidos = []
    for p, count, vts in partidos_raw:
        partidos.append({
            'partido': p,
            'prefeituras': count,
            'pct': round(count * 100.0 / 184, 1),
            'votos': int(vts),
            'cor': PARTY_COLORS.get(p, '#94a3b8')
        })

    # 3. 184 Municípios com Centróides e Prefeito Eleito
    with open(CATALOG_PATH, 'r', encoding='utf-8') as f:
        catalog = json.load(f)

    for m in catalog:
        part = m.get('prefeito_eleito', {}).get('partido', '')
        m['cor'] = PARTY_COLORS.get(part, '#94a3b8')

    # 4. Geral 2026 Estadual
    def get_geral_ce(cargo, limit=20):
        raw = con.execute("""
            SELECT nr_votavel, nm_votavel, SUM(qt_votos) as total_votos
            FROM votacao_2026
            WHERE ds_cargo = ?
            GROUP BY nr_votavel, nm_votavel
            ORDER BY total_votos DESC
            LIMIT ?
        """, [cargo, limit]).fetchall()
        total = sum(r[2] for r in raw)
        res = []
        for num, nome, vts in raw:
            prefix = int(str(num)[:2]) if len(str(num)) >= 2 else int(num)
            sigla = PARTY_MAP.get(prefix, '')
            nome_c = nome.strip()
            nome_fmt = f"{nome_c} – {sigla}" if sigla and not nome_c.endswith(f"– {sigla}") else nome_c
            res.append({
                'num': num,
                'nome': nome_fmt,
                'partido': sigla,
                'votos': int(vts),
                'pct': round(vts * 100.0 / total, 1) if total > 0 else 0
            })
        return res

    lead_part = partidos[0]['partido']
    lead_pref = partidos[0]['prefeituras']
    macro_payload = {
        'info': {
            'cd_municipio': 'CE',
            'nm_municipio': 'Ceará (Estado Inteiro)',
            'total_eleitores': int(tot[0]),
            'total_municipios': int(tot[1]),
            'total_locais': int(tot[2]),
            'total_secoes': int(tot[3]),
            'center': [-5.2, -39.3],
            'zoom': 7,
            'partido_lider': f"{lead_part} ({lead_pref} prefeituras)",
            'prefeito_eleito': {
                'nome': f"Líder: {lead_part} ({lead_pref} prefeituras)",
                'partido': lead_part,
                'votos': partidos[0]['votos'],
                'pct': partidos[0]['pct']
            }
        },
        'partidos_prefeituras': partidos,
        'municipios': catalog,
        'geral_2026': {
            'governador': get_geral_ce('Governador', 6),
            'senador': get_geral_ce('Senador', 6),
            'dep_federal': get_geral_ce('Deputado Federal', 22),
            'dep_estadual': get_geral_ce('Deputado Estadual', 30)
        }
    }

    os.makedirs(os.path.dirname(OUTPUT_MACRO), exist_ok=True)
    with open(OUTPUT_MACRO, 'w', encoding='utf-8') as f:
        json.dump(macro_payload, f, ensure_ascii=False)

    size_kb = os.path.getsize(OUTPUT_MACRO) / 1024
    print(f"[OK] ceara_macro.json gerado em {time.time()-t0:.2f}s ({size_kb:.1f} KB)")
    con.close()

if __name__ == '__main__':
    build_macro()
