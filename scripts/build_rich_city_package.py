# -*- coding: utf-8 -*-
"""
Gerador de Pacotes Territoriais Ricos (Voronoi, Bairros, Duelo, Bancada, Colégios, Presidente, Governador)
Baseado na arquitetura e estilo consagrados de Juazeiro do Norte (build_dashboard.py)
"""
import os
import json
import time
import duckdb
import numpy as np
from scipy.spatial import Voronoi
from shapely.geometry import Polygon, MultiPoint, mapping
from shapely.ops import unary_union

DB_PATH = "data/ceara_eleicoes.duckdb"
OUTPUT_DIR = "outputs/ce/data"

PARTY_MAP = {
    10: 'REPUBLICANOS', 11: 'PP', 12: 'PDT', 13: 'PT', 14: 'MISSÃO',
    15: 'MDB', 16: 'PSTU', 18: 'REDE', 20: 'PODE', 21: 'PCB',
    22: 'PL', 23: 'CIDADANIA', 25: 'PRD', 27: 'DC', 28: 'PRTB',
    29: 'PCO', 30: 'NOVO', 33: 'MOBILIZA', 35: 'PMB', 36: 'AGIR',
    40: 'PSB', 43: 'PV', 44: 'UNIÃO', 45: 'PSDB', 50: 'PSOL',
    55: 'PSD', 65: 'PCdoB', 70: 'AVANTE', 77: 'SOLIDARIEDADE', 80: 'UP'
}

VEREADORES_OVERRIDE = {
    45555: ('LUCÃO', 'JOSÉ LUCAS ALVES FERREIRA', 'PSDB'),
    36222: ('FELIPE MIKAEL', 'FELIPE MIKAEL VASQUES MONTEIRO', 'AGIR'),
    55789: ('DR. BENJAMIM', 'FRANCISCO BENJAMIM DE MOURA', 'PSD'),
}

ELEITOS_DE_2026 = {
    10123, 10333, 11111, 11222, 11555, 13013, 13111, 13123, 13131, 13133,
    13222, 13258, 13456, 13700, 15000, 15222, 15333, 22022, 22221, 22222,
    22777, 33000, 40100, 40111, 40114, 40123, 40200, 40222, 40333, 40444,
    40555, 40700, 40777, 40789, 40888, 44000, 44111, 44444, 44456, 45222,
    45456, 50555, 55333, 55555, 55888
}

ELEITOS_DF_2026 = {
    2222, 2555, 5511, 1515, 5533, 1333, 1234, 4040, 2299, 4444,
    4445, 5588, 2277, 1322, 1222, 1200, 1111, 4455, 5555, 1313,
    1212, 1500
}

def clean_name(s):
    if not s: return ''
    return (s.replace('\ufffd', '')
             .replace('GLDSON', 'GLÊDSON')
             .replace('JOS ', 'JOSÉ ')
             .replace('VINCIUS', 'VINÍCIUS')
             .replace('GREGRIO', 'GREGÓRIO')
             .replace('ARAUJO', 'ARAÚJO')
             .replace('MENESES', 'MENEZES')
             .replace('INCIO', 'INÁCIO')
             .replace('FLAVIO', 'FLÁVIO')
             .strip())

def format_cand(num, urna, comp, part, cargo=None):
    if num in VEREADORES_OVERRIDE:
        urna, comp, p = VEREADORES_OVERRIDE[num]
        part = p or part
    if not part:
        prefix = int(str(num)[:2]) if len(str(num)) >= 2 else int(num)
        part = PARTY_MAP.get(prefix, '')
    urna = clean_name(urna)
    comp = clean_name(comp)
    part = (part or '').strip()
    sigla_str = f' – {part}' if part else ''
    
    if urna and comp and urna.upper() != comp.upper():
        return f"{urna} ({comp}){sigla_str}"
    elif urna:
        return f"{urna}{sigla_str}"
    elif comp:
        return f"{comp}{sigla_str}"
    else:
        return f"Candidato {num}{sigla_str}"

def voronoi_finite_polygons_2d(vor, radius=None):
    if vor.points.shape[0] < 3:
        return [], []
    pts = vor.points
    if radius is None:
        radius = pts.ptp().max() * 2
    all_ridges = {}
    for (p1, p2), (v1, v2) in zip(vor.ridge_points, vor.ridge_vertices):
        all_ridges.setdefault(p1, []).append((p2, v1, v2))
        all_ridges.setdefault(p2, []).append((p1, v1, v2))
    center = vor.points.mean(axis=0)
    new_regions = []
    new_vertices = vor.vertices.tolist()
    for p1, region in enumerate(vor.point_region):
        vertices = vor.regions[region]
        if all(v >= 0 for v in vertices) and len(vertices) > 0:
            new_regions.append(vertices)
            continue
        ridges = all_ridges.get(p1, [])
        new_region = [v for v in vertices if v >= 0]
        for p2, v1, v2 in ridges:
            if v2 < 0:
                v1, v2 = v2, v1
            if v1 < 0:
                t = vor.points[p2] - vor.points[p1]
                t_norm = np.linalg.norm(t)
                if t_norm > 0:
                    t /= t_norm
                    n = np.array([-t[1], t[0]])
                    midpoint = vor.points[[p1, p2]].mean(axis=0)
                    direction = np.sign(np.dot(midpoint - center, n)) * n
                    far_point = vor.vertices[v2] + direction * radius
                    new_vertices.append(far_point.tolist())
                    new_region.append(len(new_vertices) - 1)
        if len(new_region) >= 3:
            vs = np.asarray([new_vertices[v] for v in new_region])
            c = vs.mean(axis=0)
            angles = np.arctan2(vs[:, 1] - c[1], vs[:, 0] - c[0])
            new_regions.append([new_region[i] for i in np.argsort(angles)])
        else:
            new_regions.append([])
    return new_regions, np.asarray(new_vertices)

def aggregate_region_votes(cols):
    v24_p, v24_v = {}, {}
    v26_p2, v26_p1, v26_de, v26_gov, v26_df = {}, {}, {}, {}, {}
    tot_el, tot_sec = 0, 0
    bairros = set()
    for c in cols:
        tot_el += c["el"]
        tot_sec += c["sec"]
        bairros.add(c["b"])
        for num, nome, tot in c["v24"]["pref"]:
            k = (num, nome)
            v24_p[k] = v24_p.get(k, 0) + tot
        for num, nome, tot in c["v24"]["ver"]:
            k = (num, nome)
            v24_v[k] = v24_v.get(k, 0) + tot
        for num, nome, tot in c["v26"]["p2"]:
            k = (num, nome)
            v26_p2[k] = v26_p2.get(k, 0) + tot
        for num, nome, tot in c["v26"]["p1"]:
            k = (num, nome)
            v26_p1[k] = v26_p1.get(k, 0) + tot
        for num, nome, tot in c["v26"]["de"]:
            k = (num, nome)
            v26_de[k] = v26_de.get(k, 0) + tot
        for num, nome, tot in c["v26"]["gov"]:
            k = (num, nome)
            v26_gov[k] = v26_gov.get(k, 0) + tot
        for num, nome, tot in c["v26"]["df"]:
            k = (num, nome)
            v26_df[k] = v26_df.get(k, 0) + tot
    return {
        "eleitores": tot_el,
        "secoes": tot_sec,
        "bairros": sorted(list(bairros)),
        "v24": {
            "pref": [[num, nome, tot] for (num, nome), tot in sorted(v24_p.items(), key=lambda x: -x[1])],
            "ver": [[num, nome, tot] for (num, nome), tot in sorted(v24_v.items(), key=lambda x: -x[1])][:80]
        },
        "v26": {
            "p2": [[num, nome, tot] for (num, nome), tot in sorted(v26_p2.items(), key=lambda x: -x[1])],
            "p1": [[num, nome, tot] for (num, nome), tot in sorted(v26_p1.items(), key=lambda x: -x[1])],
            "gov": [[num, nome, tot] for (num, nome), tot in sorted(v26_gov.items(), key=lambda x: -x[1])],
            "df": [[num, nome, tot] for (num, nome), tot in sorted(v26_df.items(), key=lambda x: -x[1])][:30],
            "de": [[num, nome, tot] for (num, nome), tot in sorted(v26_de.items(), key=lambda x: -x[1])][:60]
        }
    }

def build_city_rich_data(con, cd_muni):
    t0 = time.time()
    cd_str = str(cd_muni)
    cd_int = int(cd_muni)

    # 1. Candidatos 2024
    cand_rows = con.execute("""
        SELECT nr_candidato, nm_urna, nm_completo, sg_partido, ds_situacao_turno, ds_cargo
        FROM candidatos_2024
        WHERE cd_municipio = ?
    """, [cd_int]).fetchall()

    cand_map = {}
    eleitos_ver = []
    for num, urna, comp, part, sit, cargo in cand_rows:
        cand_map[(cargo, num)] = (urna, comp, part, sit)
        if cargo == 'VEREADOR' and 'ELEITO' in (sit or '').upper() and 'NÃO' not in (sit or '').upper():
            eleitos_ver.append(num)

    # 2. Locais de votação
    locais_raw = con.execute("""
        SELECT 
            nr_zona,
            nr_local_votacao,
            nm_local_votacao,
            nm_bairro,
            ds_endereco,
            AVG(CASE WHEN lat BETWEEN -9.0 AND -2.0 AND lon BETWEEN -43.0 AND -36.0 THEN lat ELSE NULL END) as lat,
            AVG(CASE WHEN lat BETWEEN -9.0 AND -2.0 AND lon BETWEEN -43.0 AND -36.0 THEN lon ELSE NULL END) as lon,
            COUNT(DISTINCT nr_secao) as secoes,
            SUM(qt_eleitores) as eleitores
        FROM locais_ce
        WHERE cd_municipio = ?
        GROUP BY nr_zona, nr_local_votacao, nm_local_votacao, nm_bairro, ds_endereco
        ORDER BY eleitores DESC
    """, [cd_str]).fetchall()

    if not locais_raw:
        return None

    nm_muni_raw = con.execute("SELECT DISTINCT nm_municipio FROM locais_ce WHERE cd_municipio = ?", [cd_str]).fetchone()[0]
    nm_muni = nm_muni_raw.title()

    valid_lats = [l[5] for l in locais_raw if l[5] is not None]
    valid_lons = [l[6] for l in locais_raw if l[6] is not None]
    center_lat = sum(valid_lats)/len(valid_lats) if valid_lats else -5.0
    center_lon = sum(valid_lons)/len(valid_lons) if valid_lons else -39.0

    def get_dynamic_regiao(lat, lon, bairro_nome):
        b = bairro_nome.upper()
        if 'RURAL' in b or 'DISTRITO' in b or 'SÍTIO' in b or 'SITIO' in b or 'ASSENTAMENTO' in b:
            return 'Zona Rural / Distritos'
        if abs(lat - center_lat) < 0.015 and abs(lon - center_lon) < 0.015:
            return 'Centro / Histórico'
        if lat > center_lat:
            return 'Vetor Norte'
        elif lat < center_lat:
            return 'Vetor Sul'
        elif lon > center_lon:
            return 'Vetor Leste'
        else:
            return 'Vetor Oeste'

    colegios = {}
    for r in locais_raw:
        z, loc_id, nome, bairro, end, lat_val, lon_val, secoes, eleitores = r
        lat = lat_val if lat_val is not None else center_lat
        lon = lon_val if lon_val is not None else center_lon
        bairro_c = clean_name(bairro) or "Centro"
        reg = get_dynamic_regiao(lat, lon, bairro_c)
        k = f"{z}_{loc_id}"

        colegios[k] = {
            "k": k, "z": z, "id": loc_id, "nm": clean_name(nome), "b": bairro_c, "reg": reg,
            "end": clean_name(end), "lat": round(lat, 6), "lon": round(lon, 6), "sec": int(secoes), "el": int(eleitores),
            "v24": {"pref": [], "ver": []},
            "v26": {"p2": [], "p1": [], "gov": [], "sen": [], "df": [], "de": []},
            "top_pref_24": None,
            "top_ver_24": None,
            "top_pres_26": None,
            "top_gov_26": None,
            "top_de_26": None,
            "top_df_26": None
        }

    secao_rows = con.execute("SELECT nr_zona, nr_secao, nr_local_votacao FROM locais_ce WHERE cd_municipio = ?", [cd_str]).fetchall()
    secao_map = {(r[0], r[1]): f"{r[0]}_{r[2]}" for r in secao_rows}

    # 3. Votos 2024 (Prefeito e Vereador)
    v24_rows = con.execute("""
        SELECT nr_zona, nr_secao, ds_cargo, nr_votavel, SUM(qt_votos) as total
        FROM votacao_2024
        WHERE cd_municipio = ? AND nr_votavel NOT IN (95, 96, 99)
        GROUP BY nr_zona, nr_secao, ds_cargo, nr_votavel
    """, [cd_str]).fetchall()

    v24_agg = {k: {"pref": {}, "ver": {}} for k in colegios}
    for z, sec, cargo, num, tot in v24_rows:
        k = secao_map.get((z, sec))
        if k and k in v24_agg:
            info = cand_map.get((cargo.upper(), num), ('', '', '', ''))
            c_name = format_cand(num, info[0], info[1], info[2], cargo)
            key_cand = (num, c_name)
            if cargo == "Prefeito":
                v24_agg[k]["pref"][key_cand] = v24_agg[k]["pref"].get(key_cand, 0) + tot
            elif cargo == "Vereador":
                v24_agg[k]["ver"][key_cand] = v24_agg[k]["ver"].get(key_cand, 0) + tot

    for k, d in v24_agg.items():
        pref_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["pref"].items(), key=lambda x: -x[1])]
        ver_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["ver"].items(), key=lambda x: -x[1])][:60]
        colegios[k]["v24"]["pref"] = pref_sorted
        colegios[k]["v24"]["ver"] = ver_sorted
        colegios[k]["top_pref_24"] = pref_sorted[0] if pref_sorted else None
        colegios[k]["top_ver_24"] = ver_sorted[0] if ver_sorted else None

    # 4. Votos Presidente 2026 (1º e 2º Turnos)
    v_pres_rows = con.execute("""
        SELECT nr_zona, nr_secao, nr_turno, nr_votavel, nm_votavel, SUM(qt_votos) as total
        FROM votacao_presidente_2026
        WHERE cd_municipio = ? AND nr_votavel NOT IN (95, 96, 99)
        GROUP BY nr_zona, nr_secao, nr_turno, nr_votavel, nm_votavel
    """, [cd_str]).fetchall()

    pres_agg = {k: {"p2": {}, "p1": {}} for k in colegios}
    for z, sec, turno, num, nome_raw, tot in v_pres_rows:
        k = secao_map.get((z, sec))
        if k and k in pres_agg:
            prefix = int(str(num)[:2]) if len(str(num)) >= 2 else int(num)
            part = PARTY_MAP.get(prefix, '')
            nome_c = clean_name(nome_raw)
            nome_fmt = f"{nome_c} – {part}" if part and not nome_c.endswith(f"– {part}") else nome_c
            key_cand = (num, nome_fmt)
            if turno == 2:
                pres_agg[k]["p2"][key_cand] = pres_agg[k]["p2"].get(key_cand, 0) + tot
            else:
                pres_agg[k]["p1"][key_cand] = pres_agg[k]["p1"].get(key_cand, 0) + tot

    # 5. Votos Gerais 2026 (Governador, Senador, DF, DE)
    v26_rows = con.execute("""
        SELECT nr_zona, nr_secao, ds_cargo, nr_votavel, nm_votavel, SUM(qt_votos) as total
        FROM votacao_2026
        WHERE cd_municipio = ? AND nr_votavel NOT IN (95, 96, 99)
        GROUP BY nr_zona, nr_secao, ds_cargo, nr_votavel, nm_votavel
    """, [cd_str]).fetchall()

    v26_agg = {k: {"gov": {}, "sen": {}, "df": {}, "de": {}} for k in colegios}
    for z, sec, cargo, num, nome_raw, tot in v26_rows:
        k = secao_map.get((z, sec))
        if k and k in v26_agg:
            prefix = int(str(num)[:2]) if len(str(num)) >= 2 else int(num)
            part = PARTY_MAP.get(prefix, '')
            nome_c = clean_name(nome_raw)
            nome_fmt = f"{nome_c} – {part}" if part and not nome_c.endswith(f"– {part}") else nome_c
            key_cand = (num, nome_fmt)
            if cargo == "Governador":
                v26_agg[k]["gov"][key_cand] = v26_agg[k]["gov"].get(key_cand, 0) + tot
            elif cargo == "Senador":
                v26_agg[k]["sen"][key_cand] = v26_agg[k]["sen"].get(key_cand, 0) + tot
            elif cargo == "Deputado Federal":
                v26_agg[k]["df"][key_cand] = v26_agg[k]["df"].get(key_cand, 0) + tot
            elif cargo == "Deputado Estadual":
                v26_agg[k]["de"][key_cand] = v26_agg[k]["de"].get(key_cand, 0) + tot

    for k, d in v26_agg.items():
        p2_sorted = [[num, nome, tot] for (num, nome), tot in sorted(pres_agg[k]["p2"].items(), key=lambda x: -x[1])]
        p1_sorted = [[num, nome, tot] for (num, nome), tot in sorted(pres_agg[k]["p1"].items(), key=lambda x: -x[1])]
        gov_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["gov"].items(), key=lambda x: -x[1])]
        sen_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["sen"].items(), key=lambda x: -x[1])]
        df_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["df"].items(), key=lambda x: -x[1])][:25]
        de_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["de"].items(), key=lambda x: -x[1])][:50]

        colegios[k]["v26"]["p2"] = p2_sorted
        colegios[k]["v26"]["p1"] = p1_sorted
        colegios[k]["v26"]["gov"] = gov_sorted
        colegios[k]["v26"]["sen"] = sen_sorted
        colegios[k]["v26"]["df"] = df_sorted
        colegios[k]["v26"]["de"] = de_sorted

        colegios[k]["top_pres_26"] = p2_sorted[0] if p2_sorted else (p1_sorted[0] if p1_sorted else None)
        colegios[k]["top_gov_26"] = gov_sorted[0] if gov_sorted else None
        colegios[k]["top_de_26"] = de_sorted[0] if de_sorted else None
        colegios[k]["top_df_26"] = df_sorted[0] if df_sorted else None

    # 6. Totais Gerais da Cidade
    geral_2024 = {"pref": [], "ver": []}
    p_tot, v_tot = {}, {}
    for c in colegios.values():
        for num, nome, tot in c["v24"]["pref"]:
            p_tot[(num, nome)] = p_tot.get((num, nome), 0) + tot
        for num, nome, tot in c["v24"]["ver"]:
            v_tot[(num, nome)] = v_tot.get((num, nome), 0) + tot
    geral_2024["pref"] = [[num, nome, tot] for (num, nome), tot in sorted(p_tot.items(), key=lambda x: -x[1])]
    geral_2024["ver"] = [[num, nome, tot] for (num, nome), tot in sorted(v_tot.items(), key=lambda x: -x[1])][:80]

    geral_2026 = {"p2": [], "p1": [], "pres": [], "gov": [], "sen": [], "df": [], "de": []}
    p2_tot, p1_tot, g_tot, s_tot, df_tot, de_tot = {}, {}, {}, {}, {}, {}
    for c in colegios.values():
        for num, nome, tot in c["v26"]["p2"]: p2_tot[(num, nome)] = p2_tot.get((num, nome), 0) + tot
        for num, nome, tot in c["v26"]["p1"]: p1_tot[(num, nome)] = p1_tot.get((num, nome), 0) + tot
        for num, nome, tot in c["v26"]["gov"]: g_tot[(num, nome)] = g_tot.get((num, nome), 0) + tot
        for num, nome, tot in c["v26"]["sen"]: s_tot[(num, nome)] = s_tot.get((num, nome), 0) + tot
        for num, nome, tot in c["v26"]["df"]: df_tot[(num, nome)] = df_tot.get((num, nome), 0) + tot
        for num, nome, tot in c["v26"]["de"]: de_tot[(num, nome)] = de_tot.get((num, nome), 0) + tot

    geral_2026["p2"] = [[num, nome, tot] for (num, nome), tot in sorted(p2_tot.items(), key=lambda x: -x[1])]
    geral_2026["p1"] = [[num, nome, tot] for (num, nome), tot in sorted(p1_tot.items(), key=lambda x: -x[1])][:10]
    geral_2026["pres"] = geral_2026["p2"]
    geral_2026["gov"] = [[num, nome, tot] for (num, nome), tot in sorted(g_tot.items(), key=lambda x: -x[1])]
    geral_2026["sen"] = [[num, nome, tot] for (num, nome), tot in sorted(s_tot.items(), key=lambda x: -x[1])]
    geral_2026["df"] = [[num, nome, tot] for (num, nome), tot in sorted(df_tot.items(), key=lambda x: -x[1])][:30]
    geral_2026["de"] = [[num, nome, tot] for (num, nome), tot in sorted(de_tot.items(), key=lambda x: -x[1])][:70]

    # 7. Partições Territoriais Voronoi (Bairros e Macrosetores)
    colegios_validos = [c for c in colegios.values() if c["lat"] is not None and c["lon"] is not None]
    b_features = []
    s_features = []
    bairros_summary = []

    b_color_palette = [
        '#38bdf8', '#818cf8', '#a78bfa', '#c084fc', '#e879f9', '#f472b6', '#fb7185',
        '#34d399', '#2dd4bf', '#22d3ee', '#60a5fa', '#4ade80', '#a3e635', '#facc15',
        '#fb923c', '#f87171', '#06b6d4', '#8b5cf6', '#10b981', '#f59e0b', '#ec4899',
        '#6366f1', '#14b8a6', '#84cc16', '#eab308', '#f97316', '#ef4444', '#0284c7'
    ]

    if len(colegios_validos) >= 4:
        pts = np.array([[c["lon"], c["lat"]] for c in colegios_validos])
        bairros_arr = [c["b"] for c in colegios_validos]
        setores_arr = [c["reg"] for c in colegios_validos]

        vor = Voronoi(pts)
        regions, vertices = voronoi_finite_polygons_2d(vor)
        mun_poly = MultiPoint(pts).convex_hull.buffer(0.015)

        cells = []
        for reg_indices in regions:
            if not reg_indices:
                cells.append(Polygon())
                continue
            poly_pts = vertices[reg_indices]
            poly = Polygon(poly_pts).intersection(mun_poly)
            cells.append(poly)

        bairros_list = sorted(list(set(bairros_arr)))
        bairro_colors = {b: b_color_palette[i % len(b_color_palette)] for i, b in enumerate(bairros_list)}

        for b_name in bairros_list:
            b_cells = [cells[i] for i, val in enumerate(bairros_arr) if val == b_name and not cells[i].is_empty]
            if not b_cells: continue
            b_colegios = [colegios_validos[i] for i, val in enumerate(bairros_arr) if val == b_name]
            agg = aggregate_region_votes(b_colegios)
            b_union = unary_union(b_cells).simplify(0.0003)
            rep = b_union.representative_point()
            reg_bairro = b_colegios[0]["reg"]
            cor_b = bairro_colors.get(b_name, '#38bdf8')

            pref = agg['v24']['pref']
            win_pref = pref[0] if pref else [None, 'Sem votos', 0]
            tot_pref = sum(x[2] for x in pref) or 1
            pct_pref = round((win_pref[2] / tot_pref) * 100, 1)

            pres = agg['v26']['p2']
            win_pres = pres[0] if pres else (agg['v26']['p1'][0] if agg['v26']['p1'] else [None, 'Sem votos', 0])
            tot_pres = sum(x[2] for x in pres) or 1
            pct_pres = round((win_pres[2] / tot_pres) * 100, 1)

            top_ver = agg['v24']['ver'][0] if agg['v24']['ver'] else [None, 'Sem votos', 0]

            b_features.append({
                'type': 'Feature',
                'properties': {
                    'nome': f"Bairro {b_name}",
                    'bairro_puro': b_name,
                    'tipo': 'bairro',
                    'macrosetor': reg_bairro,
                    'cor': cor_b,
                    'eleitores': agg['eleitores'],
                    'secoes': agg['secoes'],
                    'qtd_colegios': len(b_colegios),
                    'bairros': [b_name],
                    'v24': agg['v24'],
                    'v26': agg['v26'],
                    'win_pref_num': win_pref[0],
                    'win_pref_nome': win_pref[1],
                    'win_pref_pct': pct_pref,
                    'win_pres_num': win_pres[0],
                    'win_pres_nome': win_pres[1],
                    'win_pres_pct': pct_pres,
                    'top_ver_num': top_ver[0],
                    'top_ver_nome': top_ver[1],
                    'top_ver_votos': top_ver[2],
                    'center': [round(rep.y, 5), round(rep.x, 5)]
                },
                'geometry': mapping(b_union)
            })

            bairros_summary.append({
                'nome': b_name,
                'macrosetor': reg_bairro,
                'cor': cor_b,
                'eleitores': agg['eleitores'],
                'secoes': agg['secoes'],
                'qtd_colegios': len(b_colegios),
                'win_pref_num': win_pref[0],
                'win_pref_nome': win_pref[1],
                'win_pref_pct': pct_pref,
                'win_pres_num': win_pres[0],
                'win_pres_nome': win_pres[1],
                'win_pres_pct': pct_pres,
                'top_ver_num': top_ver[0],
                'top_ver_nome': top_ver[1],
                'top_ver_votos': top_ver[2],
                'center': [round(rep.y, 5), round(rep.x, 5)]
            })

        # Macrosetores
        setores_list = sorted(list(set(setores_arr)))
        s_colors = {'Centro / Histórico': '#06b6d4', 'Vetor Norte': '#f59e0b', 'Vetor Sul': '#10b981', 'Vetor Leste': '#8b5cf6', 'Vetor Oeste': '#ec4899', 'Zona Rural / Distritos': '#f43f5e'}
        for s_name in setores_list:
            s_cells = [cells[i] for i, val in enumerate(setores_arr) if val == s_name and not cells[i].is_empty]
            if not s_cells: continue
            s_colegios = [colegios_validos[i] for i, val in enumerate(setores_arr) if val == s_name]
            agg = aggregate_region_votes(s_colegios)
            s_union = unary_union(s_cells).simplify(0.0003)
            rep = s_union.representative_point()
            cor_s = s_colors.get(s_name, '#38bdf8')
            s_features.append({
                'type': 'Feature',
                'properties': {
                    'nome': s_name,
                    'tipo': 'macrosetor',
                    'cor': cor_s,
                    'eleitores': agg['eleitores'],
                    'secoes': agg['secoes'],
                    'qtd_colegios': len(s_colegios),
                    'bairros': agg['bairros'],
                    'v24': agg['v24'],
                    'v26': agg['v26'],
                    'center': [round(rep.y, 5), round(rep.x, 5)]
                },
                'geometry': mapping(s_union)
            })

    bairros_summary.sort(key=lambda x: -x["eleitores"])

    tot_el = sum(c["el"] for c in colegios.values())
    tot_sec = sum(c["sec"] for c in colegios.values())

    city_pkg = {
        "nm_municipio": nm_muni,
        "cd_municipio": cd_int,
        "tot_eleitores": tot_el,
        "tot_secoes": tot_sec,
        "center": [round(center_lat, 5), round(center_lon, 5)],
        "colegios": list(colegios.values()),
        "geral_2024": geral_2024,
        "geral_2026": geral_2026,
        "territorios_tre": {"type": "FeatureCollection", "features": []},
        "territorios_setores": {"type": "FeatureCollection", "features": s_features},
        "territorios_bairros": {"type": "FeatureCollection", "features": b_features},
        "ranking_bairros": bairros_summary,
        "eleitos_ver": sorted(list(set(eleitos_ver))),
        "eleitos_de": sorted(list(ELEITOS_DE_2026)),
        "eleitos_df": sorted(list(ELEITOS_DF_2026)),
        "eleitos_sen": [131]
    }
    return city_pkg

def main():
    print("[*] Conectando ao DuckDB Ceará e gerando pacotes ricos com Presidente...")
    t_start = time.time()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    con = duckdb.connect(DB_PATH)

    cd_rows = con.execute("SELECT DISTINCT cd_municipio FROM locais_ce ORDER BY cd_municipio").fetchall()
    total_mun = len(cd_rows)
    print(f"[*] Processando {total_mun} municípios do Ceará...")

    for i, (cd,) in enumerate(cd_rows):
        pkg = build_city_rich_data(con, cd)
        if pkg:
            out_file = os.path.join(OUTPUT_DIR, f"{cd}_rich.json")
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(pkg, f, ensure_ascii=False)
            if (i + 1) % 20 == 0 or (i + 1) == total_mun:
                print(f"    [{i+1}/{total_mun}] {pkg['nm_municipio']} gerado com sucesso!")

    con.close()
    print(f"[OK] Todos os {total_mun} municípios gerados com Presidente e Voronoi em {time.time()-t_start:.1f}s!")

if __name__ == "__main__":
    main()
