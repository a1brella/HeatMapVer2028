# -*- coding: utf-8 -*-
"""
Gerador da Base de Dados e Portal Estadual do Ceará (184 Municípios)
Inteligência Eleitoral 2024 / 2026 / 2028
"""
import os
import io
import json
import time
import duckdb

DB_PATH = "data/ceara_eleicoes.duckdb"
OUTPUT_DIR = "outputs/ce"
DATA_DIR = os.path.join(OUTPUT_DIR, "data")
CATALOG_PATH = os.path.join(OUTPUT_DIR, "catalog.json")

# Overrides manuais consagrados
VEREADORES_OVERRIDE = {
    45555: ('LUCÃO', 'JOSÉ LUCAS ALVES FERREIRA', 'PSDB'),
    36222: ('FELIPE MIKAEL', 'FELIPE MIKAEL VASQUES MONTEIRO', 'AGIR'),
    55789: ('DR. BENJAMIM', 'FRANCISCO BENJAMIM DE MOURA', 'PSD'),
}

PARTY_MAP = {
    10: 'REPUBLICANOS', 11: 'PP', 12: 'PDT', 13: 'PT', 14: 'MISSÃO',
    15: 'MDB', 16: 'PSTU', 18: 'REDE', 20: 'PODE', 21: 'PCB',
    22: 'PL', 23: 'CIDADANIA', 25: 'PRD', 27: 'DC', 28: 'PRTB',
    29: 'PCO', 30: 'NOVO', 33: 'MOBILIZA', 35: 'PMB', 36: 'AGIR',
    40: 'PSB', 43: 'PV', 44: 'UNIÃO', 45: 'PSDB', 50: 'PSOL',
    55: 'PSD', 65: 'PCdoB', 70: 'AVANTE', 77: 'SOLIDARIEDADE', 80: 'UP'
}

def clean_text(s):
    if not s:
        return ""
    return (s.replace("\ufffd", "")
             .replace("GLDSON", "GLÊDSON")
             .replace("JOS ", "JOSÉ ")
             .replace("VINCIUS", "VINÍCIUS")
             .replace("GREGRIO", "GREGÓRIO")
             .replace("ARAUJO", "ARAÚJO")
             .replace("MENESES", "MENEZES")
             .replace("INCIO", "INÁCIO")
             .replace("FLAVIO", "FLÁVIO")
             .strip())

def format_candidate_name(num, urna, comp, part):
    urna = clean_text(urna)
    comp = clean_text(comp)
    part = (part or '').strip()

    if num in VEREADORES_OVERRIDE:
        urna, comp, p_override = VEREADORES_OVERRIDE[num]
        part = p_override or part

    if not part:
        prefix = int(str(num)[:2]) if len(str(num)) >= 2 else int(num)
        part = PARTY_MAP.get(prefix, '')

    sigla_str = f" – {part}" if part else ""
    if urna and comp:
        if urna.upper() != comp.upper():
            return f"{urna} ({comp}){sigla_str}"
        return f"{comp}{sigla_str}"
    
    return f"{comp or urna}{sigla_str}"

def export_all_cities():
    os.makedirs(DATA_DIR, exist_ok=True)
    t_start = time.time()
    
    print(f"[*] Conectando ao DuckDB: {DB_PATH}...")
    con = duckdb.connect(DB_PATH)
    con.execute("PRAGMA threads=4;")

    print("[*] Listando todos os municípios do Ceará...")
    muni_list = con.execute("""
        SELECT 
            l.cd_municipio,
            l.nm_municipio,
            COUNT(DISTINCT l.nr_secao) as total_secoes,
            COUNT(DISTINCT l.nr_local_votacao) as total_locais,
            SUM(l.qt_eleitores) as total_eleitores
        FROM locais_ce l
        GROUP BY l.cd_municipio, l.nm_municipio
        ORDER BY total_eleitores DESC
    """).fetchall()

    print(f"[OK] {len(muni_list)} municípios encontrados. Iniciando extração serial otimizada...")

    catalog = []
    
    for idx, (cd_str, nm_muni, tot_sec, tot_loc, tot_eleit) in enumerate(muni_list, 1):
        cd_int = int(cd_str)
        nm_title = nm_muni.title()

        # 1. Locais de votação
        locais_raw = con.execute("""
            SELECT 
                nr_local_votacao,
                nm_local_votacao,
                nm_bairro,
                ds_endereco,
                AVG(CASE WHEN lat BETWEEN -9.0 AND -2.0 AND lon BETWEEN -43.0 AND -36.0 THEN lat ELSE NULL END) as lat,
                AVG(CASE WHEN lat BETWEEN -9.0 AND -2.0 AND lon BETWEEN -43.0 AND -36.0 THEN lon ELSE NULL END) as lon,
                SUM(qt_eleitores) as eleitores,
                COUNT(DISTINCT nr_secao) as secoes_count
            FROM locais_ce
            WHERE cd_municipio = ?
            GROUP BY nr_local_votacao, nm_local_votacao, nm_bairro, ds_endereco
            ORDER BY eleitores DESC
        """, [cd_str]).fetchall()

        valid_lats = [l[4] for l in locais_raw if l[4] is not None]
        valid_lons = [l[5] for l in locais_raw if l[5] is not None]
        center_lat = sum(valid_lats)/len(valid_lats) if valid_lats else -5.0
        center_lon = sum(valid_lons)/len(valid_lons) if valid_lons else -39.0

        locais = []
        bairros_agg = {}
        for l in locais_raw:
            loc_lat = l[4] if l[4] is not None else center_lat
            loc_lon = l[5] if l[5] is not None else center_lon
            bairro_nome = clean_text(l[2]) or "Centro / Não Informado"
            loc_eleit = int(l[6])
            
            locais.append({
                'id': l[0],
                'nome': clean_text(l[1]),
                'bairro': bairro_nome,
                'endereco': clean_text(l[3]),
                'lat': round(loc_lat, 6),
                'lon': round(loc_lon, 6),
                'eleitores': loc_eleit,
                'secoes': int(l[7])
            })
            
            if bairro_nome not in bairros_agg:
                bairros_agg[bairro_nome] = {'bairro': bairro_nome, 'eleitores': 0, 'locais_count': 0}
            bairros_agg[bairro_nome]['eleitores'] += loc_eleit
            bairros_agg[bairro_nome]['locais_count'] += 1

        # 2. Votos por escola para Prefeito
        pref_locais_raw = con.execute("""
            SELECT 
                l.nr_local_votacao,
                v.nr_votavel,
                SUM(v.qt_votos) as votos
            FROM votacao_2024 v
            JOIN locais_ce l 
                ON v.cd_municipio = l.cd_municipio 
                AND v.nr_zona = l.nr_zona 
                AND v.nr_secao = l.nr_secao
            WHERE v.cd_municipio = ? AND v.ds_cargo = 'Prefeito'
            GROUP BY l.nr_local_votacao, v.nr_votavel
        """, [cd_str]).fetchall()

        pref_local_map = {}
        for lid, cand_num, vts in pref_locais_raw:
            pref_local_map.setdefault(cand_num, {})[lid] = int(vts)

        # Candidatos a Prefeito
        prefeitos_raw = con.execute("""
            SELECT 
                v.nr_votavel,
                c.nm_urna,
                COALESCE(c.nm_completo, v.nm_votavel) as nm_completo,
                c.sg_partido,
                c.ds_situacao_turno,
                SUM(v.qt_votos) as total_votos
            FROM votacao_2024 v
            LEFT JOIN candidatos_2024 c 
                ON CAST(v.cd_municipio AS INT) = c.cd_municipio 
                AND v.nr_votavel = c.nr_candidato 
                AND c.ds_cargo = 'PREFEITO'
            WHERE v.cd_municipio = ? AND v.ds_cargo = 'Prefeito'
            GROUP BY v.nr_votavel, c.nm_urna, c.nm_completo, v.nm_votavel, c.sg_partido, c.ds_situacao_turno
            ORDER BY total_votos DESC
        """, [cd_str]).fetchall()

        total_votos_pref = sum(p[5] for p in prefeitos_raw)
        prefeitos = []
        prefeito_eleito = None
        for p in prefeitos_raw:
            num, urna, comp, part, sit, vts = p
            sit_str = sit or ''
            eleito = ('ELEITO' in sit_str.upper()) and ('NÃO' not in sit_str.upper())
            formatted_name = format_candidate_name(num, urna, comp, part)
            pct = round(vts * 100.0 / total_votos_pref, 1) if total_votos_pref > 0 else 0

            cand_obj = {
                'num': num,
                'nome': formatted_name,
                'urna': clean_text(urna) or formatted_name,
                'comp': clean_text(comp),
                'partido': part or '',
                'votos': int(vts),
                'pct': pct,
                'eleito': eleito,
                'votos_por_local': pref_local_map.get(num, {})
            }
            prefeitos.append(cand_obj)
            if (eleito or prefeito_eleito is None) and cand_obj['pct'] > 0:
                prefeito_eleito = cand_obj

        # 3. Vereadores
        vereadores_raw = con.execute("""
            SELECT 
                v.nr_votavel,
                c.nm_urna,
                COALESCE(c.nm_completo, v.nm_votavel) as nm_completo,
                c.sg_partido,
                c.ds_situacao_turno,
                SUM(v.qt_votos) as total_votos
            FROM votacao_2024 v
            LEFT JOIN candidatos_2024 c 
                ON CAST(v.cd_municipio AS INT) = c.cd_municipio 
                AND v.nr_votavel = c.nr_candidato 
                AND c.ds_cargo = 'VEREADOR'
            WHERE v.cd_municipio = ? AND v.ds_cargo = 'Vereador'
            GROUP BY v.nr_votavel, c.nm_urna, c.nm_completo, v.nm_votavel, c.sg_partido, c.ds_situacao_turno
            ORDER BY total_votos DESC
        """, [cd_str]).fetchall()

        # Votos por escola para os Top 35 vereadores
        top_ver_nums = [v[0] for v in vereadores_raw[:35]]
        ver_local_map = {}
        if top_ver_nums:
            nums_str = ','.join(map(str, top_ver_nums))
            ver_locais_raw = con.execute(f"""
                SELECT 
                    l.nr_local_votacao,
                    v.nr_votavel,
                    SUM(v.qt_votos) as votos
                FROM votacao_2024 v
                JOIN locais_ce l 
                    ON v.cd_municipio = l.cd_municipio 
                    AND v.nr_zona = l.nr_zona 
                    AND v.nr_secao = l.nr_secao
                WHERE v.cd_municipio = ? AND v.ds_cargo = 'Vereador' AND v.nr_votavel IN ({nums_str})
                GROUP BY l.nr_local_votacao, v.nr_votavel
            """, [cd_str]).fetchall()
            for lid, cand_num, vts in ver_locais_raw:
                ver_local_map.setdefault(cand_num, {})[lid] = int(vts)

        total_votos_ver = sum(v[5] for v in vereadores_raw)
        vereadores = []
        eleitos_count = 0
        for v in vereadores_raw[:60]:
            num, urna, comp, part, sit, vts = v
            sit_str = sit or ''
            eleito = ('ELEITO' in sit_str.upper()) and ('NÃO' not in sit_str.upper())
            if eleito:
                eleitos_count += 1
            formatted_name = format_candidate_name(num, urna, comp, part)

            vereadores.append({
                'num': num,
                'nome': formatted_name,
                'urna': clean_text(urna) or formatted_name,
                'comp': clean_text(comp),
                'partido': part or '',
                'votos': int(vts),
                'pct': round(vts * 100.0 / total_votos_ver, 1) if total_votos_ver > 0 else 0,
                'eleito': eleito,
                'situacao': sit_str,
                'votos_por_local': ver_local_map.get(num, {})
            })

        # 4. Dados 2026/Gerais (Governador, Senador, Deputados)
        def get_geral(cargo, limit=15):
            raw = con.execute("""
                SELECT nr_votavel, nm_votavel, SUM(qt_votos) as total_votos
                FROM votacao_2026
                WHERE cd_municipio = ? AND ds_cargo = ?
                GROUP BY nr_votavel, nm_votavel
                ORDER BY total_votos DESC
                LIMIT ?
            """, [cd_str, cargo, limit]).fetchall()
            total_cargo = sum(r[2] for r in raw)
            res = []
            for num, nome, vts in raw:
                nome_c = clean_text(nome)
                prefix = int(str(num)[:2]) if len(str(num)) >= 2 else int(num)
                sigla = PARTY_MAP.get(prefix, '')
                nome_fmt = f"{nome_c} – {sigla}" if sigla and not nome_c.endswith(f"– {sigla}") else nome_c
                res.append({
                    'num': num,
                    'nome': nome_fmt,
                    'partido': sigla,
                    'votos': int(vts),
                    'pct': round(vts * 100.0 / total_cargo, 1) if total_cargo > 0 else 0
                })
            return res

        geral_2026 = {
            'governador': get_geral('Governador', 8),
            'senador': get_geral('Senador', 8),
            'dep_federal': get_geral('Deputado Federal', 15),
            'dep_estadual': get_geral('Deputado Estadual', 15)
        }

        # Bairros ordenados
        bairros_list = sorted(bairros_agg.values(), key=lambda b: b['eleitores'], reverse=True)

        # Montar JSON da Cidade
        cidade_payload = {
            'info': {
                'cd_municipio': cd_str,
                'nm_municipio': nm_title,
                'total_eleitores': int(tot_eleit),
                'total_secoes': int(tot_sec),
                'total_locais': len(locais),
                'center': [round(center_lat, 5), round(center_lon, 5)],
                'prefeito_eleito': {
                    'nome': prefeito_eleito['nome'] if prefeito_eleito else "Indisponível",
                    'partido': prefeito_eleito['partido'] if prefeito_eleito else "",
                    'votos': prefeito_eleito['votos'] if prefeito_eleito else 0,
                    'pct': prefeito_eleito['pct'] if prefeito_eleito else 0
                },
                'total_vereadores_eleitos': eleitos_count
            },
            'locais': locais,
            'bairros': bairros_list[:40],
            'prefeitos': prefeitos,
            'vereadores': vereadores,
            'geral_2026': geral_2026
        }

        city_file = os.path.join(DATA_DIR, f"{cd_str}.json")
        with open(city_file, 'w', encoding='utf-8') as f:
            json.dump(cidade_payload, f, ensure_ascii=False)

        # Adicionar ao Catálogo Master
        catalog.append({
            'cd': cd_str,
            'nome': nm_title,
            'slug': nm_muni.lower().replace(' ', '-'),
            'eleitores': int(tot_eleit),
            'locais': len(locais),
            'secoes': int(tot_sec),
            'center': [round(center_lat, 5), round(center_lon, 5)],
            'prefeito_eleito': cidade_payload['info']['prefeito_eleito'],
            'total_vereadores': eleitos_count
        })

        if idx % 20 == 0 or idx == len(muni_list):
            print(f"  [{idx}/{len(muni_list)}] {nm_title} ({tot_eleit:,} eleitores) -> {city_file}")

    # Salvar catalog.json
    with open(CATALOG_PATH, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)

    con.close()
    print(f"\n[SUCESSO] Todos os 184 municípios exportados em {time.time()-t_start:.1f}s!")
    print(f"Catálogo mestre gerado em: {CATALOG_PATH}")

if __name__ == '__main__':
    export_all_cities()
