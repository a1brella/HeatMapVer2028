# -*- coding: utf-8 -*-
"""
Gerador genérico por UF de pacotes territoriais ricos (*_rich.json + cities_index.json)
compatível com o Atlas Ceará/Brasil (outputs/atlas.js) e com o Portal Scrolltide.

Uso:
    python scripts/build_uf_packages.py --uf BA
"""
import argparse
import csv
import io
import json
import math
import os
import statistics
import time
import urllib.request
import zipfile
from collections import defaultdict

import numpy as np
from scipy.spatial import Voronoi
from shapely.geometry import MultiPoint, Point, Polygon, mapping
from shapely.ops import unary_union

DOWNLOAD_DIR = os.path.join("data", "downloads")

PARTY_MAP = {
    10: "REPUBLICANOS", 11: "PP", 12: "PDT", 13: "PT", 14: "MISSÃO",
    15: "MDB", 16: "PSTU", 18: "REDE", 20: "PODE", 21: "PCB",
    22: "PL", 23: "CIDADANIA", 25: "PRD", 27: "DC", 28: "PRTB",
    29: "PCO", 30: "NOVO", 33: "MOBILIZA", 35: "PMB", 36: "AGIR",
    40: "PSB", 43: "PV", 44: "UNIÃO", 45: "PSDB", 50: "PSOL",
    55: "PSD", 65: "PCdoB", 70: "AVANTE", 77: "SOLIDARIEDADE", 80: "UP",
}

CARGO_2024_MAP = {
    "PREFEITO": "pref",
    "VEREADOR": "ver",
}

CARGO_2026_MAP = {
    "GOVERNADOR": "gov",
    "SENADOR": "sen",
    "DEPUTADO FEDERAL": "df",
    "DEPUTADO ESTADUAL": "de",
    "DEPUTADO DISTRITAL": "de",
}


def norm_party(part: str) -> str:
    p = (part or "").strip()
    up = p.upper()
    if up in ("PC DO B", "PCDOB"):
        return "PCdoB"
    if up in ("UNIÃO BRASIL", "UNIAO BRASIL", "UNIAO"):
        return "UNIÃO"
    if up == "MISSAO":
        return "MISSÃO"
    return p


def clean_name(s: str) -> str:
    if not s:
        return ""
    return s.replace("\ufffd", "").strip()


def party_from_num(num: int) -> str:
    s = str(num)
    prefix = int(s[:2]) if len(s) >= 2 else int(s)
    return PARTY_MAP.get(prefix, "")


def format_cand(num: int, urna: str, comp: str, part: str) -> str:
    part = norm_party(part) or party_from_num(num)
    urna = clean_name(urna)
    comp = clean_name(comp)
    sigla_str = f" – {part}" if part else ""
    if urna and comp and urna.upper() != comp.upper():
        return f"{urna} ({comp}){sigla_str}"
    if urna:
        return f"{urna}{sigla_str}"
    if comp:
        return f"{comp}{sigla_str}"
    return f"Candidato {num}{sigla_str}"


def ensure_download(url: str, dst: str) -> None:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst) and os.path.getsize(dst) > 1024 * 1024:
        print(f"[CACHE] {dst} ({os.path.getsize(dst)/1048576:.1f} MB)")
        return
    print(f"[DOWN] {url} -> {dst}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    tmp = dst + ".part"
    with urllib.request.urlopen(req, timeout=180) as resp, open(tmp, "wb") as f:
        while True:
            chunk = resp.read(2 * 1024 * 1024)
            if not chunk:
                break
            f.write(chunk)
    os.replace(tmp, dst)
    print(f"[OK] {dst} ({os.path.getsize(dst)/1048576:.1f} MB)")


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
        "bairros": sorted(bairros),
        "v24": {
            "pref": [[num, nome, tot] for (num, nome), tot in sorted(v24_p.items(), key=lambda x: -x[1])],
            "ver": [[num, nome, tot] for (num, nome), tot in sorted(v24_v.items(), key=lambda x: -x[1])][:80],
        },
        "v26": {
            "p2": [[num, nome, tot] for (num, nome), tot in sorted(v26_p2.items(), key=lambda x: -x[1])],
            "p1": [[num, nome, tot] for (num, nome), tot in sorted(v26_p1.items(), key=lambda x: -x[1])],
            "gov": [[num, nome, tot] for (num, nome), tot in sorted(v26_gov.items(), key=lambda x: -x[1])],
            "df": [[num, nome, tot] for (num, nome), tot in sorted(v26_df.items(), key=lambda x: -x[1])][:30],
            "de": [[num, nome, tot] for (num, nome), tot in sorted(v26_de.items(), key=lambda x: -x[1])][:60],
        },
    }


def load_locais_uf(uf: str):
    """Lê locais de votação e seções do ZIP nacional para a UF informada."""
    zip_path = os.path.join(DOWNLOAD_DIR, "eleitorado_local_votacao_2024.zip")
    ensure_download(
        "https://cdn.tse.jus.br/estatistica/sead/odsele/eleitorado_locais_votacao/eleitorado_local_votacao_2024.zip",
        zip_path,
    )
    muni_names = {}
    # (cd, z, loc_id) -> {nm, b, end, lats, lons, secoes, el}
    locais = defaultdict(lambda: {"nm": "", "b": "", "end": "", "lats": [], "lons": [], "secoes": set(), "el": 0})
    secao_map = {}  # (cd, z, sec) -> "z_loc"

    with zipfile.ZipFile(zip_path, "r") as zf:
        csv_name = [n for n in zf.namelist() if n.endswith(".csv")][0]
        with zf.open(csv_name) as f:
            reader = csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
            for r in reader:
                if r.get("SG_UF", "").strip().upper() != uf:
                    continue
                if r.get("NR_TURNO", "").strip() != "1":
                    continue
                cd = r.get("CD_MUNICIPIO", "").strip()
                nm_muni = clean_name(r.get("NM_MUNICIPIO", ""))
                if cd and nm_muni:
                    muni_names[cd] = nm_muni
                z = int(r.get("NR_ZONA", 0) or 0)
                sec = int(r.get("NR_SECAO", 0) or 0)
                loc_id = int(r.get("NR_LOCAL_VOTACAO", 0) or 0)
                el = int(r.get("QT_ELEITOR_SECAO", 0) or 0)
                loc_key = (cd, z, loc_id)
                rec = locais[loc_key]
                if not rec["nm"]:
                    rec["nm"] = clean_name(r.get("NM_LOCAL_VOTACAO", ""))
                    rec["b"] = clean_name(r.get("NM_BAIRRO", "")) or "Centro"
                    rec["end"] = clean_name(r.get("DS_ENDERECO", ""))
                rec["secoes"].add(sec)
                rec["el"] += el
                secao_map[(cd, z, sec)] = f"{z}_{loc_id}"
                try:
                    la = float(r.get("NR_LATITUDE", "").replace(",", "."))
                    lo = float(r.get("NR_LONGITUDE", "").replace(",", "."))
                    if -34.0 <= la <= 6.0 and -74.5 <= lo <= -32.0:
                        rec["lats"].append(la)
                        rec["lons"].append(lo)
                except ValueError:
                    pass

    return muni_names, locais, secao_map


def load_cands_2024(uf: str):
    zip_path = os.path.join(DOWNLOAD_DIR, "consulta_cand_2024.zip")
    ensure_download(
        "https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand/consulta_cand_2024.zip",
        zip_path,
    )
    cand_map = {}  # (cd, cargo_up, num) -> (urna, comp, part, sit)
    eleitos_ver = defaultdict(set)
    with zipfile.ZipFile(zip_path, "r") as zf:
        matches = [n for n in zf.namelist() if n.endswith(f"_{uf}.csv")]
        if not matches:
            return cand_map, eleitos_ver
        with zf.open(matches[0]) as f:
            reader = csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
            for r in reader:
                cd = r.get("SG_UE", "").strip()
                cargo = r.get("DS_CARGO", "").strip().upper()
                num = int(r.get("NR_CANDIDATO", 0) or 0)
                urna = clean_name(r.get("NM_URNA_CANDIDATO", ""))
                comp = clean_name(r.get("NM_CANDIDATO", ""))
                part = norm_party(r.get("SG_PARTIDO", ""))
                sit = clean_name(r.get("DS_SIT_TOT_TURNO", ""))
                cand_map[(cd, cargo, num)] = (urna, comp, part, sit)
                if cargo == "VEREADOR" and "ELEITO" in sit.upper() and "NÃO" not in sit.upper():
                    eleitos_ver[cd].add(num)
    return cand_map, eleitos_ver


def load_cands_2026(uf: str):
    zip_path = os.path.join(DOWNLOAD_DIR, "consulta_cand_2026.zip")
    ensure_download(
        "https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand/consulta_cand_2026.zip",
        zip_path,
    )
    cand_map = {}  # (cargo_up, num) -> (urna, comp, part, sit)
    eleitos = {"de": set(), "df": set(), "sen": set()}
    with zipfile.ZipFile(zip_path, "r") as zf:
        for suffix in (f"_{uf}.csv", "_BRASIL.csv"):
            matches = [n for n in zf.namelist() if n.endswith(suffix)]
            if not matches:
                continue
            with zf.open(matches[0]) as f:
                reader = csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
                for r in reader:
                    if r.get("SG_UF", "").strip().upper() not in (uf, "BR"):
                        continue
                    cargo = r.get("DS_CARGO", "").strip().upper()
                    num = int(r.get("NR_CANDIDATO", 0) or 0)
                    urna = clean_name(r.get("NM_URNA_CANDIDATO", ""))
                    comp = clean_name(r.get("NM_CANDIDATO", ""))
                    part = norm_party(r.get("SG_PARTIDO", ""))
                    sit = clean_name(r.get("DS_SIT_TOT_TURNO", ""))
                    cand_map[(cargo, num)] = (urna, comp, part, sit)
                    sit_u = sit.upper()
                    if "ELEITO" in sit_u and "NÃO" not in sit_u:
                        if cargo in ("DEPUTADO ESTADUAL", "DEPUTADO DISTRITAL"):
                            eleitos["de"].add(num)
                        elif cargo == "DEPUTADO FEDERAL":
                            eleitos["df"].add(num)
                        elif cargo == "SENADOR":
                            eleitos["sen"].add(num)
    return cand_map, eleitos


def load_votes_2024(uf: str, secao_map):
    zip_path = os.path.join(DOWNLOAD_DIR, f"votacao_secao_2024_{uf}.zip")
    if uf == "DF":
        return {}
    ensure_download(
        f"https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_secao/votacao_secao_2024_{uf}.zip",
        zip_path,
    )
    # votes[(cd, loc_k)][cargo_key][num] = total (prioriza turno final se houver 2 turnos para Prefeito)
    raw_by_turn = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))  # (cd, cargo_key, turno) -> {loc_k: {num: tot}}
    with zipfile.ZipFile(zip_path, "r") as zf:
        csv_name = [n for n in zf.namelist() if n.endswith(".csv")][0]
        with zf.open(csv_name) as f:
            reader = csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
            for r in reader:
                num = int(r.get("NR_VOTAVEL", 0) or 0)
                if num in (95, 96, 99):
                    continue
                cargo_up = r.get("DS_CARGO", "").strip().upper()
                ck = CARGO_2024_MAP.get(cargo_up)
                if not ck:
                    continue
                cd = r.get("CD_MUNICIPIO", "").strip()
                z = int(r.get("NR_ZONA", 0) or 0)
                sec = int(r.get("NR_SECAO", 0) or 0)
                turno = int(r.get("NR_TURNO", 1) or 1)
                tot = int(r.get("QT_VOTOS", 0) or 0)
                loc_k = secao_map.get((cd, z, sec))
                if not loc_k:
                    loc_id = int(r.get("NR_LOCAL_VOTACAO", 0) or 0)
                    if loc_id:
                        loc_k = f"{z}_{loc_id}"
                if loc_k:
                    raw_by_turn[(cd, ck, turno)][loc_k][num] += tot

    # Consolida por município usando o turno 1 (evita somar 1º + 2º turno duplicando eleitores)
    out = defaultdict(lambda: {"pref": defaultdict(dict), "ver": defaultdict(dict)})
    for (cd, ck, turno), by_loc in raw_by_turn.items():
        if turno != 1:
            continue
        for loc_k, cands in by_loc.items():
            out[cd][ck][loc_k] = dict(cands)
    return out


def load_votes_2026(uf: str, secao_map):
    zip_uf = os.path.join(DOWNLOAD_DIR, f"votacao_secao_2026_{uf}.zip")
    zip_br = os.path.join(DOWNLOAD_DIR, "votacao_secao_2026_BR.zip")
    ensure_download(
        f"https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_secao/votacao_secao_2026_{uf}.zip",
        zip_uf,
    )
    ensure_download(
        "https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_secao/votacao_secao_2026_BR.zip",
        zip_br,
    )
    out = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(int))))  # cd -> ck -> loc_k -> (num, nm) -> tot

    # Estadual/Federal UF
    with zipfile.ZipFile(zip_uf, "r") as zf:
        csv_name = [n for n in zf.namelist() if n.endswith(".csv")][0]
        with zf.open(csv_name) as f:
            reader = csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
            for r in reader:
                num = int(r.get("NR_VOTAVEL", 0) or 0)
                if num in (95, 96, 99):
                    continue
                cargo_up = r.get("DS_CARGO", "").strip().upper()
                ck = CARGO_2026_MAP.get(cargo_up)
                if not ck:
                    continue
                turno = int(r.get("NR_TURNO", 1) or 1)
                if ck == "gov" and turno != 1:
                    continue
                cd = r.get("CD_MUNICIPIO", "").strip()
                z = int(r.get("NR_ZONA", 0) or 0)
                sec = int(r.get("NR_SECAO", 0) or 0)
                tot = int(r.get("QT_VOTOS", 0) or 0)
                nm = clean_name(r.get("NM_VOTAVEL", ""))
                loc_k = secao_map.get((cd, z, sec))
                if not loc_k:
                    loc_id = int(r.get("NR_LOCAL_VOTACAO", 0) or 0)
                    if loc_id:
                        loc_k = f"{z}_{loc_id}"
                if loc_k:
                    out[cd][ck][loc_k][(num, nm)] += tot

    # Presidente BR filtrado pela UF
    with zipfile.ZipFile(zip_br, "r") as zf:
        csv_name = [n for n in zf.namelist() if n.endswith(".csv")][0]
        with zf.open(csv_name) as f:
            reader = csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
            for r in reader:
                if r.get("SG_UF", "").strip().upper() != uf:
                    continue
                num = int(r.get("NR_VOTAVEL", 0) or 0)
                if num in (95, 96, 99):
                    continue
                turno = int(r.get("NR_TURNO", 1) or 1)
                ck = "p2" if turno == 2 else "p1"
                cd = r.get("CD_MUNICIPIO", "").strip()
                z = int(r.get("NR_ZONA", 0) or 0)
                sec = int(r.get("NR_SECAO", 0) or 0)
                tot = int(r.get("QT_VOTOS", 0) or 0)
                nm = clean_name(r.get("NM_VOTAVEL", ""))
                loc_k = secao_map.get((cd, z, sec))
                if not loc_k:
                    loc_id = int(r.get("NR_LOCAL_VOTACAO", 0) or 0)
                    if loc_id:
                        loc_k = f"{z}_{loc_id}"
                if loc_k:
                    out[cd][ck][loc_k][(num, nm)] += tot

    return out


def build_city_package(
    cd, nm_muni_raw, muni_locais, cand24, eleitos_ver_set, cand26, eleitos26, votes24_city, votes26_city
):
    nm_muni = nm_muni_raw.title().replace(" Do ", " do ").replace(" Da ", " da ").replace(" De ", " de ").replace(" Dos ", " dos ").replace(" Das ", " das ")

    all_lats = [la for rec in muni_locais.values() for la in rec["lats"]]
    all_lons = [lo for rec in muni_locais.values() for lo in rec["lons"]]
    med_lat = statistics.median(all_lats) if all_lats else -12.97
    med_lon = statistics.median(all_lons) if all_lons else -38.51

    # Remove outliers > 1.5 grau da mediana do município
    valid_lats = [la for la in all_lats if abs(la - med_lat) <= 1.5]
    valid_lons = [lo for lo in all_lons if abs(lo - med_lon) <= 1.5]
    center_lat = sum(valid_lats) / len(valid_lats) if valid_lats else med_lat
    center_lon = sum(valid_lons) / len(valid_lons) if valid_lons else med_lon

    def get_regiao(lat, lon, bairro_nome):
        b = bairro_nome.upper()
        if any(tag in b for tag in ("RURAL", "DISTRITO", "SÍTIO", "SITIO", "ASSENTAMENTO", "POVOADO", "FAZENDA")):
            return "Zona Rural / Distritos"
        if lat is None or lon is None:
            return "Sem Coordenadas"
        if abs(lat - center_lat) < 0.015 and abs(lon - center_lon) < 0.015:
            return "Centro / Histórico"
        if lat > center_lat:
            return "Vetor Norte"
        if lat < center_lat:
            return "Vetor Sul"
        if lon > center_lon:
            return "Vetor Leste"
        return "Vetor Oeste"

    colegios = {}
    for (_, z, loc_id), rec in sorted(muni_locais.items(), key=lambda item: -item[1]["el"]):
        lats_f = [la for la in rec["lats"] if abs(la - center_lat) <= 1.5]
        lons_f = [lo for lo in rec["lons"] if abs(lo - center_lon) <= 1.5]
        lat = round(sum(lats_f) / len(lats_f), 6) if (lats_f and lons_f) else None
        lon = round(sum(lons_f) / len(lons_f), 6) if (lats_f and lons_f) else None
        bairro_c = rec["b"] or "Centro"
        k = f"{z}_{loc_id}"
        colegios[k] = {
            "k": k, "z": z, "id": loc_id, "nm": rec["nm"], "b": bairro_c,
            "reg": get_regiao(lat, lon, bairro_c), "end": rec["end"],
            "lat": lat, "lon": lon,
            "sec": len(rec["secoes"]), "el": int(rec["el"]),
            "v24": {"pref": [], "ver": []},
            "v26": {"p2": [], "p1": [], "gov": [], "sen": [], "df": [], "de": []},
            "top_pref_24": None, "top_ver_24": None,
            "top_pres_26": None, "top_gov_26": None, "top_de_26": None, "top_df_26": None,
        }

    # Preencher 2024
    for k, col in colegios.items():
        pref_dict = votes24_city["pref"].get(k, {})
        ver_dict = votes24_city["ver"].get(k, {})
        pref_list = []
        for num, tot in sorted(pref_dict.items(), key=lambda x: -x[1]):
            info = cand24.get((cd, "PREFEITO", num), ("", "", "", ""))
            pref_list.append([num, format_cand(num, info[0], info[1], info[2]), tot])
        ver_list = []
        for num, tot in sorted(ver_dict.items(), key=lambda x: -x[1])[:60]:
            info = cand24.get((cd, "VEREADOR", num), ("", "", "", ""))
            ver_list.append([num, format_cand(num, info[0], info[1], info[2]), tot])
        col["v24"]["pref"] = pref_list
        col["v24"]["ver"] = ver_list
        col["top_pref_24"] = pref_list[0] if pref_list else None
        col["top_ver_24"] = ver_list[0] if ver_list else None

    # Preencher 2026
    cargo_lookup = {
        "p1": "PRESIDENTE", "p2": "PRESIDENTE",
        "gov": "GOVERNADOR", "sen": "SENADOR",
        "df": "DEPUTADO FEDERAL", "de": "DEPUTADO ESTADUAL",
    }
    caps = {"df": 25, "de": 50}
    for k, col in colegios.items():
        for ck, cargo_up in cargo_lookup.items():
            raw_d = votes26_city.get(ck, {}).get(k, {})
            # Agrupa por número para unificar nomes idênticos
            by_num = defaultdict(int)
            fallback_nm = {}
            for (num, nm_raw), tot in raw_d.items():
                by_num[num] += tot
                fallback_nm[num] = nm_raw
            rows_sorted = []
            for num, tot in sorted(by_num.items(), key=lambda x: -x[1]):
                info = cand26.get((cargo_up, num))
                if info:
                    label = format_cand(num, info[0], info[1], info[2])
                else:
                    label = format_cand(num, fallback_nm.get(num, ""), "", "")
                rows_sorted.append([num, label, tot])
            if ck in caps:
                rows_sorted = rows_sorted[:caps[ck]]
            col["v26"][ck] = rows_sorted
        p2, p1 = col["v26"]["p2"], col["v26"]["p1"]
        col["top_pres_26"] = p2[0] if p2 else (p1[0] if p1 else None)
        col["top_gov_26"] = col["v26"]["gov"][0] if col["v26"]["gov"] else None
        col["top_de_26"] = col["v26"]["de"][0] if col["v26"]["de"] else None
        col["top_df_26"] = col["v26"]["df"][0] if col["v26"]["df"] else None

    # Totais gerais
    def sum_field(year_key, field, limit=None):
        acc = {}
        for col in colegios.values():
            for num, nome, tot in col[year_key][field]:
                acc[(num, nome)] = acc.get((num, nome), 0) + tot
        res = [[num, nome, tot] for (num, nome), tot in sorted(acc.items(), key=lambda x: -x[1])]
        return res[:limit] if limit else res

    geral_2024 = {"pref": sum_field("v24", "pref"), "ver": sum_field("v24", "ver", 80)}
    p2_tot = sum_field("v26", "p2")
    geral_2026 = {
        "p2": p2_tot,
        "p1": sum_field("v26", "p1", 10),
        "pres": p2_tot,
        "gov": sum_field("v26", "gov"),
        "sen": sum_field("v26", "sen"),
        "df": sum_field("v26", "df", 30),
        "de": sum_field("v26", "de", 70),
    }

    # Voronoi territorial por bairro e macrosetor
    colegios_validos = [c for c in colegios.values() if c["lat"] is not None and c["lon"] is not None]
    b_features, s_features, bairros_summary = [], [], []
    b_palette = [
        "#38bdf8", "#818cf8", "#a78bfa", "#c084fc", "#e879f9", "#f472b6", "#fb7185",
        "#34d399", "#2dd4bf", "#22d3ee", "#60a5fa", "#4ade80", "#a3e635", "#facc15",
        "#fb923c", "#f87171", "#06b6d4", "#8b5cf6", "#10b981", "#f59e0b", "#ec4899",
        "#6366f1", "#14b8a6", "#84cc16", "#eab308", "#f97316", "#ef4444", "#0284c7",
    ]
    # Jitter espiral 2D caso colégios compartilhem coordenadas (evita colinearidade no Qhull)
    seen_pts = {}
    pts_list = []
    for idx, c in enumerate(colegios_validos):
        pt = (c["lon"], c["lat"])
        if pt in seen_pts:
            n = seen_pts[pt]
            seen_pts[pt] = n + 1
            ang = n * 2.399963229728653
            rad = 1e-4 * math.sqrt(n)
            pts_list.append([c["lon"] + rad * math.cos(ang), c["lat"] + rad * math.sin(ang)])
        else:
            seen_pts[pt] = 1
            pts_list.append([c["lon"], c["lat"]])

    if len(pts_list) >= 1:
        pts = np.array(pts_list)
        bairros_arr = [c["b"] for c in colegios_validos]
        setores_arr = [c["reg"] for c in colegios_validos]
        cells = None
        if len(pts_list) >= 4:
            try:
                vor = Voronoi(pts, qhull_options="Qbb Qc Qz QJ")
                regions, vertices = voronoi_finite_polygons_2d(vor)
                mun_poly = MultiPoint(pts).convex_hull.buffer(0.015)
                cells = []
                for reg_idx in regions:
                    if not reg_idx:
                        cells.append(Polygon())
                        continue
                    cells.append(Polygon(vertices[reg_idx]).intersection(mun_poly))
            except Exception:
                cells = None
        if cells is None:
            cells = [Point(p[0], p[1]).buffer(0.008) for p in pts_list]

        bairros_list = sorted(set(bairros_arr))
        b_colors = {b: b_palette[i % len(b_palette)] for i, b in enumerate(bairros_list)}

        for b_name in bairros_list:
            b_cells = [cells[i] for i, val in enumerate(bairros_arr) if val == b_name and not cells[i].is_empty]
            if not b_cells:
                continue
            b_cols = [colegios_validos[i] for i, val in enumerate(bairros_arr) if val == b_name]
            agg = aggregate_region_votes(b_cols)
            b_union = unary_union(b_cells).simplify(0.0003)
            rep = b_union.representative_point()
            cor_b = b_colors.get(b_name, "#38bdf8")

            pref = agg["v24"]["pref"]
            win_pref = pref[0] if pref else [None, "Sem votos", 0]
            pct_pref = round((win_pref[2] / (sum(x[2] for x in pref) or 1)) * 100, 1)

            pres = agg["v26"]["p2"] or agg["v26"]["p1"]
            win_pres = pres[0] if pres else [None, "Sem votos", 0]
            pct_pres = round((win_pres[2] / (sum(x[2] for x in pres) or 1)) * 100, 1)
            top_ver = agg["v24"]["ver"][0] if agg["v24"]["ver"] else [None, "Sem votos", 0]

            b_features.append({
                "type": "Feature",
                "properties": {
                    "nome": f"Bairro {b_name}", "bairro_puro": b_name, "tipo": "bairro",
                    "macrosetor": b_cols[0]["reg"], "cor": cor_b,
                    "eleitores": agg["eleitores"], "secoes": agg["secoes"],
                    "qtd_colegios": len(b_cols), "bairros": [b_name],
                    "v24": agg["v24"], "v26": agg["v26"],
                    "win_pref_num": win_pref[0], "win_pref_nome": win_pref[1], "win_pref_pct": pct_pref,
                    "win_pres_num": win_pres[0], "win_pres_nome": win_pres[1], "win_pres_pct": pct_pres,
                    "top_ver_num": top_ver[0], "top_ver_nome": top_ver[1], "top_ver_votos": top_ver[2],
                    "center": [round(rep.y, 5), round(rep.x, 5)],
                },
                "geometry": mapping(b_union),
            })
            bairros_summary.append({
                "nome": b_name, "macrosetor": b_cols[0]["reg"], "cor": cor_b,
                "eleitores": agg["eleitores"], "secoes": agg["secoes"], "qtd_colegios": len(b_cols),
                "win_pref_num": win_pref[0], "win_pref_nome": win_pref[1], "win_pref_pct": pct_pref,
                "win_pres_num": win_pres[0], "win_pres_nome": win_pres[1], "win_pres_pct": pct_pres,
                "top_ver_num": top_ver[0], "top_ver_nome": top_ver[1], "top_ver_votos": top_ver[2],
                "center": [round(rep.y, 5), round(rep.x, 5)],
            })

        s_colors = {
            "Centro / Histórico": "#06b6d4", "Vetor Norte": "#f59e0b", "Vetor Sul": "#10b981",
            "Vetor Leste": "#8b5cf6", "Vetor Oeste": "#ec4899", "Zona Rural / Distritos": "#f43f5e",
        }
        for s_name in sorted(set(setores_arr)):
            s_cells = [cells[i] for i, val in enumerate(setores_arr) if val == s_name and not cells[i].is_empty]
            if not s_cells:
                continue
            s_cols = [colegios_validos[i] for i, val in enumerate(setores_arr) if val == s_name]
            agg = aggregate_region_votes(s_cols)
            s_union = unary_union(s_cells).simplify(0.0003)
            rep = s_union.representative_point()
            s_features.append({
                "type": "Feature",
                "properties": {
                    "nome": s_name, "tipo": "macrosetor", "cor": s_colors.get(s_name, "#38bdf8"),
                    "eleitores": agg["eleitores"], "secoes": agg["secoes"],
                    "qtd_colegios": len(s_cols), "bairros": agg["bairros"],
                    "v24": agg["v24"], "v26": agg["v26"],
                    "center": [round(rep.y, 5), round(rep.x, 5)],
                },
                "geometry": mapping(s_union),
            })

    bairros_summary.sort(key=lambda x: -x["eleitores"])
    tot_el = sum(c["el"] for c in colegios.values())
    tot_sec = sum(c["sec"] for c in colegios.values())

    return {
        "nm_municipio": nm_muni,
        "sg_uf": None,  # preenchido no caller
        "cd_municipio": int(cd),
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
        "eleitos_ver": sorted(eleitos_ver_set),
        "eleitos_de": sorted(eleitos26["de"]),
        "eleitos_df": sorted(eleitos26["df"]),
        "eleitos_sen": sorted(eleitos26["sen"]),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--uf", required=True, help="Sigla da UF (ex: BA, SP, CE)")
    args = parser.parse_args()
    uf = args.uf.strip().upper()
    out_dir = os.path.join("outputs", uf.lower(), "data")
    os.makedirs(out_dir, exist_ok=True)

    t0 = time.time()
    print(f"[*] Iniciando pipeline para UF={uf}...")

    print("[1/5] Carregando locais de votação 2024...")
    muni_names, locais, secao_map = load_locais_uf(uf)
    print(f"  -> {len(muni_names)} municípios, {len(locais)} colégios, {len(secao_map)} seções ({time.time()-t0:.1f}s)")

    print("[2/5] Carregando candidatos 2024 e 2026...")
    cand24, eleitos_ver = load_cands_2024(uf)
    cand26, eleitos26 = load_cands_2026(uf)
    print(f"  -> {len(cand24)} cands 2024, {len(cand26)} cands 2026")

    print("[3/5] Carregando votação por seção 2024...")
    votes24 = load_votes_2024(uf, secao_map)

    print("[4/5] Carregando votação por seção 2026 (UF + Presidente BR)...")
    votes26 = load_votes_2026(uf, secao_map)

    # Agrupar locais por cd_municipio
    by_muni = defaultdict(dict)
    for (cd, z, loc_id), rec in locais.items():
        by_muni[cd][(cd, z, loc_id)] = rec

    print(f"[5/5] Gerando pacotes *_rich.json em {out_dir}...")
    cities_idx = []
    total = len(by_muni)
    for i, cd in enumerate(sorted(by_muni)):
        muni_locais = by_muni[cd]
        pkg = build_city_package(
            cd,
            muni_names.get(cd, cd),
            muni_locais,
            cand24,
            eleitos_ver.get(cd, set()),
            cand26,
            eleitos26,
            votes24.get(cd, {"pref": {}, "ver": {}}),
            votes26.get(cd, {}),
        )
        pkg["sg_uf"] = uf
        out_path = os.path.join(out_dir, f"{cd}_rich.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(pkg, f, ensure_ascii=False)
        cities_idx.append({
            "cd": str(cd),
            "uf": uf,
            "nome": pkg["nm_municipio"],
            "eleitores": pkg["tot_eleitores"],
            "locais": len(pkg["colegios"]),
            "secoes": pkg["tot_secoes"],
        })
        if (i + 1) % 50 == 0 or (i + 1) == total:
            print(f"  [{i+1}/{total}] {pkg['nm_municipio']} ({len(pkg['colegios'])} locais)")

    cities_idx.sort(key=lambda x: -x["eleitores"])
    idx_path = os.path.join(out_dir, "cities_index.json")
    with open(idx_path, "w", encoding="utf-8") as f:
        json.dump(cities_idx, f, ensure_ascii=False, indent=2)

    # Atualiza índice unificado em outputs/cities_index.json combinando todas as UFs geradas
    combined = []
    seen_cds = set()
    for entry in sorted(os.listdir("outputs")):
        uf_dir = os.path.join("outputs", entry, "data", "cities_index.json")
        if len(entry) == 2 and os.path.isfile(uf_dir):
            uf_code = entry.upper()
            with open(uf_dir, "r", encoding="utf-8") as f:
                for item in json.load(f):
                    cd_str = str(item["cd"])
                    if cd_str in seen_cds:
                        continue
                    seen_cds.add(cd_str)
                    item["uf"] = item.get("uf") or uf_code
                    combined.append(item)
    combined.sort(key=lambda x: -x["eleitores"])
    with open(os.path.join("outputs", "cities_index.json"), "w", encoding="utf-8") as f:
        json.dump(combined, f, ensure_ascii=False, indent=2)

    print(f"[OK] UF={uf} concluída: {len(cities_idx)} municípios em {time.time()-t0:.1f}s! (Índice unificado: {len(combined)} municípios)")


if __name__ == "__main__":
    main()
