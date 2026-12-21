import zipfile
import csv
import io
import os
import json
import sqlite3
import numpy as np
from scipy.spatial import Voronoi
from shapely.geometry import Polygon, MultiPolygon, Point, box, MultiPoint, mapping
from shapely.ops import unary_union

DB_PATH = os.path.join("data", "juazeiro_eleicoes.db")
OUTPUT_HTML_LOCAL = os.path.join("outputs", "dashboard_juazeiro.html")
ARTIFACT_DIR = r"C:\Users\rafae\.gemini\antigravity\brain\bcc95f81-95f5-4a0b-aa29-8a65568e7864"
ARTIFACT_HTML = os.path.join(ARTIFACT_DIR, "dashboard_juazeiro.html")

def clean_name(s):
    if not s: return ""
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

PARTY_MAP = {
    10: 'REPUBLICANOS', 11: 'PP', 12: 'PDT', 13: 'PT', 14: 'MISSÃO',
    15: 'MDB', 16: 'PSTU', 18: 'REDE', 20: 'PODE', 21: 'PCB',
    22: 'PL', 23: 'CIDADANIA', 25: 'PRD', 27: 'DC', 28: 'PRTB',
    29: 'PCO', 30: 'NOVO', 33: 'MOBILIZA', 35: 'PMB', 36: 'AGIR',
    40: 'PSB', 43: 'PV', 44: 'UNIÃO', 45: 'PSDB', 50: 'PSOL',
    55: 'PSD', 65: 'PCdoB', 70: 'AVANTE', 77: 'SOLIDARIEDADE', 80: 'UP'
}


# ==============================================================================
# CARREGAMENTO DE CANDIDATOS A VEREADOR DE JUAZEIRO DO NORTE (TSE ELEIÇÕES 2024)
# ==============================================================================
VEREADORES_INFO = {}
try:
    _base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    _cand_zip = os.path.join(_base_dir, 'data', 'downloads', 'consulta_cand_2024.zip')
    if os.path.exists(_cand_zip):
        with zipfile.ZipFile(_cand_zip) as _z:
            with _z.open('consulta_cand_2024_CE.csv') as _raw:
                _f = io.TextIOWrapper(_raw, encoding='latin-1')
                _reader = csv.DictReader(_f, delimiter=';')
                for _r in _reader:
                    if 'JUAZEIRO DO NORTE' in _r.get('NM_UE', '').upper() and _r.get('DS_CARGO', '').upper() == 'VEREADOR':
                        try:
                            _num = int(_r['NR_CANDIDATO'])
                            _urna = clean_name(_r.get('NM_URNA_CANDIDATO', '')).strip()
                            _comp = clean_name(_r.get('NM_CANDIDATO', '')).strip()
                            _part = _r.get('SG_PARTIDO', '').strip()
                            VEREADORES_INFO[_num] = (_urna, _comp, _part)
                        except:
                            pass
except Exception as _e:
    print(f"[WARN] Erro ao carregar consulta_cand_2024: {_e}")

# Apelidos / Nomes de Urna consagrados na política local de Juazeiro do Norte
VEREADORES_OVERRIDE = {
    45555: ('LUCÃO', 'JOSÉ LUCAS ALVES FERREIRA', 'PSDB'),
    36222: ('FELIPE MIKAEL', 'FELIPE MIKAEL VASQUES MONTEIRO', 'AGIR'),
    55789: ('DR. BENJAMIM', 'FRANCISCO BENJAMIM DE MOURA', 'PSD'),
}

def format_cand(num, nome, cargo=None):
    # Formatação solicitada para Vereadores: NOME PELO QUAL É CONHECIDO (NOME COMPLETO) – SIGLA
    if cargo == "Vereador" or (cargo is None and len(str(num)) == 5):
        urna, comp, part = None, None, None
        if num in VEREADORES_OVERRIDE:
            urna, comp, part = VEREADORES_OVERRIDE[num]
        elif num in VEREADORES_INFO:
            urna, comp, part = VEREADORES_INFO[num]

        if urna and comp:
            if not part:
                prefix = int(str(num)[:2]) if len(str(num)) >= 2 else int(num)
                part = PARTY_MAP.get(prefix, '')
            sigla_str = f" – {part}" if part else ""
            if urna.upper() != comp.upper():
                return f"{urna} ({comp}){sigla_str}"
            else:
                return f"{comp}{sigla_str}"

    name = clean_name(nome)
    try:
        prefix = int(str(num)[:2]) if len(str(num)) >= 2 else int(num)
        sigla = PARTY_MAP.get(prefix, '')
        if sigla and not name.endswith(f"– {sigla}") and not name.endswith(f"- {sigla}"):
            return f"{name} – {sigla}"
    except:
        pass
    return name

# 21 VEREADORES ELEITOS EM JUAZEIRO DO NORTE (2024)
ELEITOS_VER_2024 = {
    36222,  # Felipe Mikael (AGIR)
    45555,  # José Lucas / Lukão (PSDB)
    55789,  # Francisco Benjamim / Dr. Benjamim (PSD)
    55100,  # Ewerton Vinícius / Vinícius Duarte (PSD)
    40777,  # Jullian de Cielio (PSB)
    40123,  # Rita Monteiro (PSB)
    55321,  # Cicinho Cabeleireiro (PSD)
    13120,  # Jacqueline Gouveia (PT)
    15555,  # Capitão Vieira (MDB)
    15222,  # Raimundo Jr (MDB)
    40000,  # Auricelia Bezerra (PSB)
    36666,  # Cleilson Móveis (AGIR)
    20000,  # Rafael Cearense / Rolim (PODE)
    27123,  # Alexandre Sobreira (DC)
    25222,  # Márcio Jóias (PRD)
    13222,  # Barbosa Neto (PT)
    22222,  # Boaz das Rotatórias (PL)
    20333,  # Professora Pg / Pergentina (PODE)
    11333,  # Vandinho Pereira (PP)
    13900,  # Bilinha (PT)
    33456   # Badú (MOBILIZA)
}

# 45 DEPUTADOS ESTADUAIS ELEITOS NO CEARÁ (ALECE) COM VOTOS EM JUAZEIRO
ELEITOS_DE_2026 = {
    10123, 10333, 11111, 11222, 11555, 13013, 13111, 13123, 13131, 13133,
    13222, 13258, 13456, 13700, 15000, 15222, 15333, 22022, 22221, 22222,
    22777, 33000, 40100, 40111, 40114, 40123, 40200, 40222, 40333, 40444,
    40555, 40700, 40777, 40789, 40888, 44000, 44111, 44444, 44456, 45222,
    45456, 50555, 55333, 55555, 55888
}

# 22 DEPUTADOS FEDERAIS ELEITOS NO CEARA COM VOTOS EM JUAZEIRO
ELEITOS_DF_2026 = {
    2222,  # Andre Fernandes (PL)
    2555,  # Junior Mano / Giordanna Mano (PL)
    5511,  # Celio Studart (PSD)
    1515,  # Yury do Paredao / Eunicio Oliveira (MDB/PL)
    5533,  # Luiz Gastao (PSD)
    1333,  # Jose Airton Cirilo (PT)
    1234,  # Andre Figueiredo (PDT)
    4040,  # Idilvan Alencar (PDT)
    2299,  # Matheus Noronha (PL)
    4444,  # Moses Rodrigues (UNIAO)
    4445,  # Dayany Bittencourt (UNIAO)
    5588,  # Fernanda Pessoa (UNIAO)
    2277,  # Dr. Jaziel (PL)
    1322,  # Jose Guimaraes (PT) / Fernando Santana
    1222,  # Eduardo Bismarck (PDT)
    1200,  # Rogerio Monteiro (PDT)
    1111,  # AJ Albuquerque (PP)
    4455,  # Danilo Forte (UNIAO)
    5555,  # Domingos Neto (PSD)
    1313,  # Luizianne Lins (PT)
    1212,  # Mauro Benevides Filho (PDT)
    1500   # Eunicio Oliveira (MDB)
}


def get_regiao(b):
    b = (b or "").upper()
    if 'RURAL' in b or 'MARROCOS' in b or 'GELI' in b:
        return 'Zona Rural / Distritos'
    if any(x in b for x in ['CENTRO', 'FRANCISCANOS', 'SAO MIGUEL', 'SALESIANOS', 'PIO XII', 'SANTO ANTONIO']):
        return 'Centro / Histórico'
    if any(x in b for x in ['HORTO', 'SALGADINHO', 'PEDRINHAS', 'FATIMA', 'TRES MARIAS', 'JUVENCIO']):
        return 'Norte / Horto & Pedrinhas'
    if any(x in b for x in ['PIRAJA', 'SANTA TEREZA', 'LIMOEIRO', 'FREI DAMIAO', 'JOAO CABRAL', 'NOVO JUAZEIRO', 'SAO JOSE']):
        return 'Leste / Pirajá & Novo Juazeiro'
    if any(x in b for x in ['TRIANGULO', 'LAGOA SECA', 'AEROPORTO', 'ROMEIRAO', 'TIRADENTES', 'TIMBAUBA', 'ANTONIO VIEIRA', 'PLANALTO', 'CAMPO ALEGRE', 'JOSE GERALDO', 'MURILO', 'LEANDRO']):
        return 'Sul / Lagoa Seca & Triângulo'
    return 'Zona Rural / Distritos'

def voronoi_finite_polygons_2d(vor, radius=None):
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
                t /= np.linalg.norm(t)
                n = np.array([-t[1], t[0]])
                midpoint = vor.points[[p1, p2]].mean(axis=0)
                direction = np.sign(np.dot(midpoint - center, n)) * n
                far_point = vor.vertices[v2] + direction * radius
                new_vertices.append(far_point.tolist())
                new_region.append(len(new_vertices) - 1)
        vs = np.asarray([new_vertices[v] for v in new_region])
        c = vs.mean(axis=0)
        angles = np.arctan2(vs[:, 1] - c[1], vs[:, 0] - c[0])
        new_regions.append([new_region[i] for i in np.argsort(angles)])
    return new_regions, np.asarray(new_vertices)

def aggregate_region_votes(cols):
    v24_p, v24_v = {}, {}
    v26_p2, v26_p1, v26_de, v26_gov, v26_df = {}, {}, {}, {}, {}
    tot_el, tot_sec = 0, 0
    bairros = set()
    for c in cols:
        tot_el += c["el"]
        tot_sec += c["sec"]
        if c["b"] and c["b"] != "ÁREA RURAL":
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
            "p1": [[num, nome, tot] for (num, nome), tot in sorted(v26_p1.items(), key=lambda x: -x[1])][:6],
            "de": [[num, nome, tot] for (num, nome), tot in sorted(v26_de.items(), key=lambda x: -x[1])][:60],
            "gov": [[num, nome, tot] for (num, nome), tot in sorted(v26_gov.items(), key=lambda x: -x[1])][:6],
            "df": [[num, nome, tot] for (num, nome), tot in sorted(v26_df.items(), key=lambda x: -x[1])][:30]
        }
    }

def build_data():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # 1. Colégios Base
    cur.execute("""
        SELECT 
            l.nr_zona,
            l.nr_local_votacao,
            COALESCE(NULLIF(l.nm_local_votacao, ''), 'LOCAL ' || l.nr_local_votacao) as nome,
            COALESCE(NULLIF(l.nm_bairro, ''), 'ÁREA RURAL') as bairro,
            l.ds_endereco,
            l.nr_latitude,
            l.nr_longitude,
            COUNT(DISTINCT l.nr_secao) as secoes,
            SUM(l.qt_eleitor_secao) as eleitores
        FROM locais_votacao l
        GROUP BY l.nr_zona, l.nr_local_votacao, l.nm_local_votacao, l.nm_bairro, l.ds_endereco, l.nr_latitude, l.nr_longitude
    """)
    colegios = {}
    for r in cur.fetchall():
        z, loc_id, nome, bairro, end, lat_s, lon_s, secoes, eleitores = r
        try:
            lat = float(lat_s) if lat_s and lat_s != '-1' and float(lat_s) < -6 else -7.215
            lon = float(lon_s) if lon_s and lon_s != '-1' and float(lon_s) < -39 else -39.315
        except:
            lat, lon = -7.215, -39.315
        k = f"{z}_{loc_id}"
        reg = get_regiao(bairro)

        colegios[k] = {
            "k": k, "z": z, "id": loc_id, "nm": clean_name(nome), "b": bairro, "reg": reg,
            "end": clean_name(end), "lat": lat, "lon": lon, "sec": secoes, "el": eleitores,
            "v24": {"pref": [], "ver": []},
            "v26": {"p2": [], "p1": [], "gov": [], "sen": [], "df": [], "de": []},
            "top_pref_24": None,
            "top_ver_24": None,
            "top_pres_26": None,
            "top_de_26": None,
            "top_gov_26": None,
            "top_df_26": None
        }

    # Mapa de Seção Eleitoral -> Colégio (Garante 100% dos votos de todas as seções)
    cur.execute("SELECT nr_zona, nr_secao, nr_local_votacao FROM locais_votacao")
    secao_map = {(r[0], r[1]): f"{r[0]}_{r[2]}" for r in cur.fetchall()}

    # 2. Votos 2024 por Colégio
    v24_agg = {k: {"pref": {}, "ver": {}} for k in colegios}
    cur.execute("""
        SELECT nr_zona, nr_secao, ds_cargo, nr_votavel, nm_votavel, SUM(qt_votos) as total
        FROM votacao_secao_2024
        WHERE nr_votavel NOT IN (95, 96, 99)
        GROUP BY nr_zona, nr_secao, ds_cargo, nr_votavel, nm_votavel
    """)
    for z, sec, cargo, num, nome, tot in cur.fetchall():
        k = secao_map.get((z, sec))
        if k and k in v24_agg:
            c_name = format_cand(num, nome, cargo)
            key_cand = (num, c_name)
            if cargo == "Prefeito":
                v24_agg[k]["pref"][key_cand] = v24_agg[k]["pref"].get(key_cand, 0) + tot
            elif cargo == "Vereador":
                v24_agg[k]["ver"][key_cand] = v24_agg[k]["ver"].get(key_cand, 0) + tot

    for k, d in v24_agg.items():
        pref_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["pref"].items(), key=lambda x: -x[1])]
        ver_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["ver"].items(), key=lambda x: -x[1])][:80]
        colegios[k]["v24"]["pref"] = pref_sorted
        colegios[k]["v24"]["ver"] = ver_sorted
        colegios[k]["top_pref_24"] = pref_sorted[0] if pref_sorted else None
        colegios[k]["top_ver_24"] = ver_sorted[0] if ver_sorted else None

    # 3. Votos 2026 por Colégio
    v26_agg = {k: {"p2": {}, "p1": {}, "gov": {}, "sen": {}, "df": {}, "de": {}} for k in colegios}
    cur.execute("""
        SELECT nr_zona, nr_secao, ds_cargo, nr_turno, nr_votavel, nm_votavel, SUM(qt_votos) as total
        FROM votacao_secao_2026
        WHERE nr_votavel NOT IN (95, 96, 99)
        GROUP BY nr_zona, nr_secao, ds_cargo, nr_turno, nr_votavel, nm_votavel
        ORDER BY total DESC
    """)
    for z, sec, cargo, turno, num, nome, tot in cur.fetchall():
        k = secao_map.get((z, sec))
        if k and k in v26_agg:
            c_name = format_cand(num, nome, cargo)
            key_cand = (num, c_name)
            if cargo == "Presidente" and turno == 2:
                v26_agg[k]["p2"][key_cand] = v26_agg[k]["p2"].get(key_cand, 0) + tot
            elif cargo == "Presidente" and turno == 1:
                v26_agg[k]["p1"][key_cand] = v26_agg[k]["p1"].get(key_cand, 0) + tot
            elif cargo == "Governador":
                v26_agg[k]["gov"][key_cand] = v26_agg[k]["gov"].get(key_cand, 0) + tot
            elif cargo == "Senador":
                v26_agg[k]["sen"][key_cand] = v26_agg[k]["sen"].get(key_cand, 0) + tot
            elif cargo == "Deputado Federal":
                v26_agg[k]["df"][key_cand] = v26_agg[k]["df"].get(key_cand, 0) + tot
            elif cargo == "Deputado Estadual":
                v26_agg[k]["de"][key_cand] = v26_agg[k]["de"].get(key_cand, 0) + tot

    for k, d in v26_agg.items():
        p2_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["p2"].items(), key=lambda x: -x[1])]
        p1_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["p1"].items(), key=lambda x: -x[1])]
        gov_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["gov"].items(), key=lambda x: -x[1])]
        sen_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["sen"].items(), key=lambda x: -x[1])]
        df_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["df"].items(), key=lambda x: -x[1])][:30]
        de_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["de"].items(), key=lambda x: -x[1])][:60]

        colegios[k]["v26"]["p2"] = p2_sorted
        colegios[k]["v26"]["p1"] = p1_sorted
        colegios[k]["v26"]["gov"] = gov_sorted
        colegios[k]["v26"]["sen"] = sen_sorted
        colegios[k]["v26"]["df"] = df_sorted
        colegios[k]["v26"]["de"] = de_sorted
        colegios[k]["top_pres_26"] = p2_sorted[0] if p2_sorted else (p1_sorted[0] if p1_sorted else None)
        colegios[k]["top_de_26"] = de_sorted[0] if de_sorted else None
        colegios[k]["top_gov_26"] = gov_sorted[0] if gov_sorted else None
        colegios[k]["top_df_26"] = df_sorted[0] if df_sorted else None

    # 4. Totais Gerais
    cur.execute("""
        SELECT ds_cargo, nr_votavel, nm_votavel, SUM(qt_votos) as total
        FROM votacao_secao_2024
        WHERE nr_votavel NOT IN (95, 96, 99)
        GROUP BY ds_cargo, nr_votavel, nm_votavel
        ORDER BY total DESC
    """)
    geral_2024 = {"pref": [], "ver": []}
    for cargo, num, nome, tot in cur.fetchall():
        c_name = format_cand(num, nome, cargo)
        if cargo == "Prefeito":
            geral_2024["pref"].append([num, c_name, tot])
        elif cargo == "Vereador" and len(geral_2024["ver"]) < 80:
            geral_2024["ver"].append([num, c_name, tot])

    cur.execute("""
        SELECT ds_cargo, nr_turno, nr_votavel, nm_votavel, SUM(qt_votos) as total
        FROM votacao_secao_2026
        WHERE nr_votavel NOT IN (95, 96, 99)
        GROUP BY ds_cargo, nr_turno, nr_votavel, nm_votavel
        ORDER BY total DESC
    """)
    geral_2026 = {"p2": [], "p1": [], "gov": [], "sen": [], "df": [], "de": []}
    for cargo, turno, num, nome, tot in cur.fetchall():
        c_name = format_cand(num, nome, cargo)
        if cargo == "Presidente" and turno == 2:
            geral_2026["p2"].append([num, c_name, tot])
        elif cargo == "Presidente" and turno == 1:
            geral_2026["p1"].append([num, c_name, tot])
        elif cargo == "Governador":
            geral_2026["gov"].append([num, c_name, tot])
        elif cargo == "Senador":
            geral_2026["sen"].append([num, c_name, tot])
        elif cargo == "Deputado Federal" and len(geral_2026["df"]) < 60:
            geral_2026["df"].append([num, c_name, tot])
        elif cargo == "Deputado Estadual" and len(geral_2026["de"]) < 90:
            geral_2026["de"].append([num, c_name, tot])

    # 5. Gerar Partições Territoriais Contíguas (Voronoi Dissolvido sem intersecções)
    colegios_validos = [c for c in colegios.values() if c["lat"] < -6 and c["lon"] < -38]
    pts = np.array([[c["lon"], c["lat"]] for c in colegios_validos])
    zonas = [c["z"] for c in colegios_validos]
    setores = [c["reg"] for c in colegios_validos]

    vor = Voronoi(pts)
    regions, vertices = voronoi_finite_polygons_2d(vor)
    mun_poly = MultiPoint(pts).convex_hull.buffer(0.012)

    cells = []
    for i, r in enumerate(regions):
        polygon = vertices[r]
        shape = Polygon(polygon).intersection(mun_poly)
        cells.append(shape)

    # A. Zonas Eleitorais Oficiais TRE-CE (28ª e 119ª)
    z_features = []
    z_colors = {28: '#06b6d4', 119: '#a855f7'}
    for z in [28, 119]:
        z_cells = [cells[i] for i, val in enumerate(zonas) if val == z and not cells[i].is_empty]
        z_colegios = [colegios_validos[i] for i, val in enumerate(zonas) if val == z]
        agg = aggregate_region_votes(z_colegios)
        z_union = unary_union(z_cells).simplify(0.0003)
        rep = z_union.representative_point()
        z_features.append({
            'type': 'Feature',
            'properties': {
                'nome': f'{z}ª Zona Eleitoral (TRE-CE)',
                'tipo': 'zona_tre',
                'zona': z,
                'cor': z_colors[z],
                'eleitores': agg['eleitores'],
                'secoes': agg['secoes'],
                'qtd_colegios': len(z_colegios),
                'bairros': agg['bairros'],
                'v24': agg['v24'],
                'v26': agg['v26'],
                'center': [round(rep.y, 5), round(rep.x, 5)]
            },
            'geometry': mapping(z_union)
        })

    # B. 5 Macrosetores Territoriais
    s_features = []
    s_colors = {
        'Centro / Histórico': '#06b6d4',
        'Leste / Pirajá & Novo Juazeiro': '#8b5cf6',
        'Sul / Lagoa Seca & Triângulo': '#10b981',
        'Norte / Horto & Pedrinhas': '#f59e0b',
        'Zona Rural / Distritos': '#f43f5e'
    }
    for s_name, cor in s_colors.items():
        s_cells = [cells[i] for i, val in enumerate(setores) if val == s_name and not cells[i].is_empty]
        if not s_cells:
            continue
        s_colegios = [colegios_validos[i] for i, val in enumerate(setores) if val == s_name]
        agg = aggregate_region_votes(s_colegios)
        s_union = unary_union(s_cells).simplify(0.0003)
        rep = s_union.representative_point()
        s_features.append({
            'type': 'Feature',
            'properties': {
                'nome': s_name,
                'tipo': 'macrosetor',
                'cor': cor,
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

    # C. 34 Bairros Territoriais Contíguos
    b_features = []
    bairros_arr = [c["b"] for c in colegios_validos]
    bairros_list = sorted(list(set(bairros_arr)))
    
    b_color_palette = [
        '#38bdf8', '#818cf8', '#a78bfa', '#c084fc', '#e879f9', '#f472b6', '#fb7185',
        '#34d399', '#2dd4bf', '#22d3ee', '#60a5fa', '#4ade80', '#a3e635', '#facc15',
        '#fb923c', '#f87171', '#06b6d4', '#8b5cf6', '#10b981', '#f59e0b', '#ec4899',
        '#6366f1', '#14b8a6', '#84cc16', '#eab308', '#f97316', '#ef4444', '#0284c7',
        '#7c3aed', '#059669', '#d97706', '#db2777', '#4f46e5', '#0d9488'
    ]
    bairro_colors = {b: b_color_palette[i % len(b_color_palette)] for i, b in enumerate(bairros_list)}
    bairros_summary = []

    for b_name in bairros_list:
        b_cells = [cells[i] for i, val in enumerate(bairros_arr) if val == b_name and not cells[i].is_empty]
        if not b_cells:
            continue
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
        win_pres = pres[0] if pres else [None, 'Sem votos', 0]
        tot_pres = sum(x[2] for x in pres) or 1
        pct_pres = round((win_pres[2] / tot_pres) * 100, 1)

        top_ver = agg['v24']['ver'][0] if agg['v24']['ver'] else [None, 'Sem votos', 0]

        b_clean = clean_name(b_name)
        b_features.append({
            'type': 'Feature',
            'properties': {
                'nome': f"Bairro {b_clean}",
                'bairro_puro': b_clean,
                'tipo': 'bairro',
                'macrosetor': reg_bairro,
                'cor': cor_b,
                'eleitores': agg['eleitores'],
                'secoes': agg['secoes'],
                'qtd_colegios': len(b_colegios),
                'bairros': [b_clean],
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
            'nome': b_clean,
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

    bairros_summary.sort(key=lambda x: -x['eleitores'])

    conn.close()

    return {
        "colegios": list(colegios.values()),
        "geral_2024": geral_2024,
        "geral_2026": geral_2026,
        "territorios_tre": {"type": "FeatureCollection", "features": z_features},
        "territorios_setores": {"type": "FeatureCollection", "features": s_features},
        "territorios_bairros": {"type": "FeatureCollection", "features": b_features},
        "ranking_bairros": bairros_summary,
        "eleitos_ver": sorted(list(ELEITOS_VER_2024)),
        "eleitos_de": sorted(list(ELEITOS_DE_2026)),
        "eleitos_df": sorted(list(ELEITOS_DF_2026)),
        "eleitos_sen": [400]
    }

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.new_template import get_html_template

def main():
    print("[*] Extraindo dados agregados com polígonos de Voronoi e lista de ELEITOS...")
    data = build_data()
    data_json = json.dumps(data, ensure_ascii=False)
    print(f"[OK] Dados extraídos: {len(data['colegios'])} colégios, {len(data['eleitos_ver'])} vereadores eleitos, {len(data['eleitos_de'])} dep. estaduais eleitos.")

    print("[*] Lendo bibliotecas locais de mapas (Leaflet)...")
    with open('data/leaflet.min.css', 'r', encoding='utf-8') as f:
        l_css = f.read()
    with open('data/leaflet.min.js', 'r', encoding='utf-8') as f:
        l_js = f.read()

    template = get_html_template()
    html = template.replace("__DATA_JSON__", data_json).replace("__LEAFLET_CSS__", l_css).replace("__LEAFLET_JS__", l_js)

    with open(OUTPUT_HTML_LOCAL, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Dashboard salvo localmente em: {OUTPUT_HTML_LOCAL}")

    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    with open(ARTIFACT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Dashboard copiado para artifact: {ARTIFACT_HTML}")

if __name__ == "__main__":
    main()
