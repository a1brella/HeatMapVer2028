# -*- coding: utf-8 -*-
"""
Pipeline em lotes para gerar todos os municípios do Brasil (27 UFs) em formato *_rich.json
gerenciando espaço em disco (baixa lotes pequenos em paralelo e apaga zips por UF após gerar).

Uso:
    python -u scripts/build_all_br.py --ufs AC AL AM ...
    python -u scripts/build_all_br.py --all
"""
import argparse
import csv
import io
import json
import os
import subprocess
import sys
import time
import zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_uf_packages import (
    CARGO_2024_MAP,
    CARGO_2026_MAP,
    DOWNLOAD_DIR,
    build_city_package,
    clean_name,
    load_cands_2024,
    load_cands_2026,
    load_votes_2024,
)

ALL_UFS = [
    "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO",
    "MA", "MG", "MS", "MT", "PA", "PB", "PE", "PI", "PR",
    "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO",
]


def curl_download(url: str, dst: str) -> None:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst) and os.path.getsize(dst) > 1024 * 1024:
        print(f"[CACHE] {dst} ({os.path.getsize(dst)/1048576:.1f} MB)", flush=True)
        return
    tmp = dst + ".part"
    if os.path.exists(tmp):
        os.remove(tmp)
    print(f"[DOWN] {os.path.basename(dst)}...", flush=True)
    t0 = time.time()
    cmd = [
        "curl.exe", "-fL", "--silent", "--show-error",
        "--retry", "3", "--retry-delay", "3",
        "--speed-time", "25", "--speed-limit", "10000",
        "-o", tmp, url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise RuntimeError(f"Falha ao baixar {url}: {res.stderr.strip()}")
    os.replace(tmp, dst)
    print(f"[OK] {os.path.basename(dst)} ({os.path.getsize(dst)/1048576:.1f} MB em {time.time()-t0:.1f}s)", flush=True)


def load_all_locais(target_ufs):
    """Lê locais de votação de 2024 (26 estados) e de 2026 (se DF estiver no alvo) em 1 passada."""
    muni_names = defaultdict(dict)  # uf -> {cd: nome}
    locais = defaultdict(lambda: defaultdict(lambda: {"nm": "", "b": "", "end": "", "lats": [], "lons": [], "secoes": set(), "el": 0}))
    secao_map = defaultdict(dict)  # uf -> {(cd, z, sec): "z_loc"}

    target_set = set(target_ufs)
    uf26 = target_set - {"DF"}
    if uf26:
        zip24 = os.path.join(DOWNLOAD_DIR, "eleitorado_local_votacao_2024.zip")
        curl_download(
            "https://cdn.tse.jus.br/estatistica/sead/odsele/eleitorado_locais_votacao/eleitorado_local_votacao_2024.zip",
            zip24,
        )
        t0 = time.time()
        with zipfile.ZipFile(zip24, "r") as zf:
            csv_name = [n for n in zf.namelist() if n.endswith(".csv")][0]
            with zf.open(csv_name) as f:
                reader = csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
                for r in reader:
                    uf = r.get("SG_UF", "").strip().upper()
                    if uf not in uf26:
                        continue
                    if r.get("NR_TURNO", "").strip() != "1":
                        continue
                    cd = r.get("CD_MUNICIPIO", "").strip()
                    nm_muni = clean_name(r.get("NM_MUNICIPIO", ""))
                    if cd and nm_muni:
                        muni_names[uf][cd] = nm_muni
                    z = int(r.get("NR_ZONA", 0) or 0)
                    sec = int(r.get("NR_SECAO", 0) or 0)
                    loc_id = int(r.get("NR_LOCAL_VOTACAO", 0) or 0)
                    el = int(r.get("QT_ELEITOR_SECAO", 0) or 0)
                    rec = locais[uf][(cd, z, loc_id)]
                    if not rec["nm"]:
                        rec["nm"] = clean_name(r.get("NM_LOCAL_VOTACAO", ""))
                        rec["b"] = clean_name(r.get("NM_BAIRRO", "")) or "Centro"
                        rec["end"] = clean_name(r.get("DS_ENDERECO", ""))
                    rec["secoes"].add(sec)
                    rec["el"] += el
                    secao_map[uf][(cd, z, sec)] = f"{z}_{loc_id}"
                    try:
                        la = float(r.get("NR_LATITUDE", "").replace(",", "."))
                        lo = float(r.get("NR_LONGITUDE", "").replace(",", "."))
                        if -34.0 <= la <= 6.0 and -74.5 <= lo <= -32.0:
                            rec["lats"].append(la)
                            rec["lons"].append(lo)
                    except ValueError:
                        pass
        print(f"[LOCAIS 2024] {len(uf26)} UFs indexadas em {time.time()-t0:.1f}s", flush=True)

    if "DF" in target_set:
        zip_loc22 = os.path.join(DOWNLOAD_DIR, "eleitorado_local_votacao_2022.zip")
        curl_download(
            "https://cdn.tse.jus.br/estatistica/sead/odsele/eleitorado_locais_votacao/eleitorado_local_votacao_2022.zip",
            zip_loc22,
        )
        t0 = time.time()
        with zipfile.ZipFile(zip_loc22, "r") as zf:
            csv_name = [n for n in zf.namelist() if n.endswith(".csv")][0]
            with zf.open(csv_name) as f:
                reader = csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
                for r in reader:
                    if r.get("SG_UF", "").strip().upper() != "DF":
                        continue
                    if r.get("NR_TURNO", "").strip() != "1":
                        continue
                    cd = r.get("CD_MUNICIPIO", "").strip()
                    nm_muni = clean_name(r.get("NM_MUNICIPIO", ""))
                    if cd and nm_muni:
                        muni_names["DF"][cd] = nm_muni
                    z = int(r.get("NR_ZONA", 0) or 0)
                    sec = int(r.get("NR_SECAO", 0) or 0)
                    loc_id = int(r.get("NR_LOCAL_VOTACAO", 0) or 0)
                    el = int(r.get("QT_ELEITOR_SECAO", 0) or 0)
                    rec = locais["DF"][(cd, z, loc_id)]
                    if not rec["nm"]:
                        rec["nm"] = clean_name(r.get("NM_LOCAL_VOTACAO", ""))
                        rec["b"] = clean_name(r.get("NM_BAIRRO", "")) or "Centro"
                        rec["end"] = clean_name(r.get("DS_ENDERECO", ""))
                    rec["secoes"].add(sec)
                    rec["el"] += el
                    secao_map["DF"][(cd, z, sec)] = f"{z}_{loc_id}"
                    try:
                        la = float(r.get("NR_LATITUDE", "").replace(",", "."))
                        lo = float(r.get("NR_LONGITUDE", "").replace(",", "."))
                        if -34.0 <= la <= 6.0 and -74.5 <= lo <= -32.0:
                            rec["lats"].append(la)
                            rec["lons"].append(lo)
                    except ValueError:
                        pass
        os.remove(zip_loc22)
        print(f"[LOCAIS 2022 DF] Indexado em {time.time()-t0:.1f}s (zip removido)", flush=True)

    return muni_names, locais, secao_map


def load_all_pres_2026(target_ufs, secao_map):
    """Lê votacao_secao_2026_BR.zip uma única vez e agrega votos de Presidente por UF/município/colégio."""
    zip_br = os.path.join(DOWNLOAD_DIR, "votacao_secao_2026_BR.zip")
    curl_download(
        "https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_secao/votacao_secao_2026_BR.zip",
        zip_br,
    )
    target_set = set(target_ufs)
    pres = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(int)))))
    t0 = time.time()
    with zipfile.ZipFile(zip_br, "r") as zf:
        csv_name = [n for n in zf.namelist() if n.endswith(".csv")][0]
        with zf.open(csv_name) as f:
            reader = csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
            for r in reader:
                uf = r.get("SG_UF", "").strip().upper()
                if uf not in target_set:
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
                loc_k = secao_map[uf].get((cd, z, sec))
                if not loc_k:
                    loc_id = int(r.get("NR_LOCAL_VOTACAO", 0) or 0)
                    if loc_id:
                        loc_k = f"{z}_{loc_id}"
                if loc_k:
                    pres[uf][cd][ck][loc_k][(num, nm)] += tot
    print(f"[PRES 2026 BR] Todas as UFs alvo indexadas em {time.time()-t0:.1f}s", flush=True)
    return pres


def load_uf_votes_2026_only(uf: str, secao_map_uf, pres_uf):
    """Lê apenas votacao_secao_2026_<UF>.zip e mescla com os votos de Presidente pré-carregados."""
    zip_uf = os.path.join(DOWNLOAD_DIR, f"votacao_secao_2026_{uf}.zip")
    out = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(int))))
    # Copia presidente pré-carregado
    for cd, cks in pres_uf.items():
        for ck, locs in cks.items():
            for loc_k, cands in locs.items():
                out[cd][ck][loc_k].update(cands)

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
                loc_k = secao_map_uf.get((cd, z, sec))
                if not loc_k:
                    loc_id = int(r.get("NR_LOCAL_VOTACAO", 0) or 0)
                    if loc_id:
                        loc_k = f"{z}_{loc_id}"
                if loc_k:
                    out[cd][ck][loc_k][(num, nm)] += tot
    return out


def rebuild_unified_index():
    combined = []
    seen_cds = set()
    for entry in sorted(os.listdir("outputs")):
        idx_file = os.path.join("outputs", entry, "data", "cities_index.json")
        if len(entry) == 2 and os.path.isfile(idx_file):
            uf_code = entry.upper()
            with open(idx_file, "r", encoding="utf-8") as f:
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
    return len(combined)


def download_batch_zips(batch_ufs):
    tasks = []
    for uf in batch_ufs:
        if uf != "DF":
            tasks.append((
                f"https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_secao/votacao_secao_2024_{uf}.zip",
                os.path.join(DOWNLOAD_DIR, f"votacao_secao_2024_{uf}.zip"),
            ))
        tasks.append((
            f"https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_secao/votacao_secao_2026_{uf}.zip",
            os.path.join(DOWNLOAD_DIR, f"votacao_secao_2026_{uf}.zip"),
        ))
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(curl_download, u, d) for u, d in tasks]
        for fut in as_completed(futs):
            fut.result()


def process_uf(uf, muni_names_uf, locais_uf, secao_map_uf, pres_uf, clean_zips=True):
    t0 = time.time()
    out_dir = os.path.join("outputs", uf.lower(), "data")
    os.makedirs(out_dir, exist_ok=True)

    cand24, eleitos_ver = load_cands_2024(uf) if uf != "DF" else ({}, {})
    cand26, eleitos26 = load_cands_2026(uf)
    votes24 = load_votes_2024(uf, secao_map_uf) if uf != "DF" else {}
    votes26 = load_uf_votes_2026_only(uf, secao_map_uf, pres_uf)

    by_muni = defaultdict(dict)
    for (cd, z, loc_id), rec in locais_uf.items():
        by_muni[cd][(cd, z, loc_id)] = rec

    cities_idx = []
    total = len(by_muni)
    for i, cd in enumerate(sorted(by_muni)):
        pkg = build_city_package(
            cd,
            muni_names_uf.get(cd, cd),
            by_muni[cd],
            cand24,
            eleitos_ver.get(cd, set()),
            cand26,
            eleitos26,
            votes24.get(cd, {"pref": {}, "ver": {}}),
            votes26.get(cd, {}),
        )
        pkg["sg_uf"] = uf
        with open(os.path.join(out_dir, f"{cd}_rich.json"), "w", encoding="utf-8") as f:
            json.dump(pkg, f, ensure_ascii=False)
        cities_idx.append({
            "cd": str(cd),
            "uf": uf,
            "nome": pkg["nm_municipio"],
            "eleitores": pkg["tot_eleitores"],
            "locais": len(pkg["colegios"]),
            "secoes": pkg["tot_secoes"],
        })

    cities_idx.sort(key=lambda x: -x["eleitores"])
    with open(os.path.join(out_dir, "cities_index.json"), "w", encoding="utf-8") as f:
        json.dump(cities_idx, f, ensure_ascii=False, indent=2)

    if clean_zips and uf not in ("CE", "BA"):
        for pat in (f"votacao_secao_2024_{uf}.zip", f"votacao_secao_2026_{uf}.zip"):
            zp = os.path.join(DOWNLOAD_DIR, pat)
            if os.path.exists(zp):
                os.remove(zp)

    tot_unified = rebuild_unified_index()
    print(f"[DONE {uf}] {total} municípios gerados em {time.time()-t0:.1f}s (total Brasil até agora: {tot_unified})", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ufs", nargs="+", help="Lista de UFs para processar")
    parser.add_argument("--all", action="store_true", help="Processar todas as UFs faltantes")
    parser.add_argument("--batch-size", type=int, default=3, help="UFs por lote de download")
    parser.add_argument("--keep-zips", action="store_true", help="Não apagar zips por UF")
    args = parser.parse_args()

    if args.all:
        targets = [
            uf for uf in ALL_UFS
            if not os.path.isfile(os.path.join("outputs", uf.lower(), "data", "cities_index.json"))
        ]
    elif args.ufs:
        targets = [u.strip().upper() for u in args.ufs]
    else:
        raise SystemExit("Informe --ufs ... ou --all")

    if not targets:
        print("[OK] Todas as 27 UFs já estão geradas!")
        return

    print(f"[*] UFs alvo ({len(targets)}): {' '.join(targets)}", flush=True)
    muni_names, locais, secao_map = load_all_locais(targets)
    pres26 = load_all_pres_2026(targets, secao_map)

    for idx in range(0, len(targets), args.batch_size):
        batch = targets[idx : idx + args.batch_size]
        print(f"\n=== LOTE {idx//args.batch_size + 1}: {' '.join(batch)} ===", flush=True)
        download_batch_zips(batch)
        for uf in batch:
            process_uf(
                uf,
                muni_names[uf],
                locais[uf],
                secao_map[uf],
                pres26[uf],
                clean_zips=not args.keep_zips,
            )

    tot_final = rebuild_unified_index()
    print(f"\n[FINAL OK] Pipeline concluído! Total no índice unificado: {tot_final} municípios.", flush=True)


if __name__ == "__main__":
    main()
