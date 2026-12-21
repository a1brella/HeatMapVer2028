# -*- coding: utf-8 -*-
"""
Download e ingestão de TODOS os votos de Presidente em 2026 para os 184 municípios do CEARÁ.
Fonte oficial: TSE votacao_secao_2026_BR.zip
Filtra apenas SG_UF = 'CE' durante a leitura do ZIP sem descompactar no disco.
"""
import os
import io
import csv
import zipfile
import urllib.request
import time
import duckdb

DOWNLOAD_DIR = os.path.join("data", "downloads")
ZIP_URL = "https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_secao/votacao_secao_2026_BR.zip"
ZIP_PATH = os.path.join(DOWNLOAD_DIR, "votacao_secao_2026_BR.zip")
DB_PATH = "data/ceara_eleicoes.duckdb"

def download_zip():
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    if os.path.exists(ZIP_PATH) and os.path.getsize(ZIP_PATH) > 1024*1024:
        print(f"[OK] Cache encontrado: {ZIP_PATH} ({os.path.getsize(ZIP_PATH)/(1024*1024):.1f} MB)")
        return
    print(f"[*] Baixando {ZIP_URL} -> {ZIP_PATH}...")
    req = urllib.request.Request(ZIP_URL, headers={"User-Agent": "Mozilla/5.0"})
    t0 = time.time()
    with urllib.request.urlopen(req) as resp, open(ZIP_PATH, "wb") as f:
        total = int(resp.headers.get("Content-Length", 0))
        downloaded = 0
        chunk_size = 4 * 1024 * 1024
        while True:
            chunk = resp.read(chunk_size)
            if not chunk:
                break
            f.write(chunk)
            downloaded += len(chunk)
            pct = (downloaded / total * 100) if total else 0
            mb = downloaded / (1024*1024)
            tot_mb = total / (1024*1024)
            print(f"    Download: {mb:.1f}MB / {tot_mb:.1f}MB ({pct:.1f}%)", end="\r")
    print(f"\n[OK] Download concluído em {time.time()-t0:.1f}s!")

def ingest_ceara_presidente():
    print("[*] Lendo ZIP e filtrando apenas SG_UF = 'CE'...")
    t0 = time.time()
    
    con = duckdb.connect(DB_PATH)
    con.execute("DROP TABLE IF EXISTS votacao_presidente_2026")
    con.execute("""
        CREATE TABLE votacao_presidente_2026 (
            nr_turno INTEGER,
            cd_municipio VARCHAR,
            nm_municipio VARCHAR,
            nr_zona INTEGER,
            nr_secao INTEGER,
            nr_votavel INTEGER,
            nm_votavel VARCHAR,
            qt_votos INTEGER
        )
    """)

    batch = []
    total_ce_rows = 0

    with zipfile.ZipFile(ZIP_PATH, 'r') as z:
        csv_files = [n for n in z.namelist() if n.endswith('.csv')]
        if not csv_files:
            print("[ERRO] Nenhum CSV encontrado no zip!")
            return
        csv_name = csv_files[0]
        print(f"[*] Lendo {csv_name} do arquivo ZIP...")
        
        with z.open(csv_name) as f:
            wrapper = io.TextIOWrapper(f, encoding="latin1")
            reader = csv.DictReader(wrapper, delimiter=";")
            
            for r in reader:
                uf = r.get("SG_UF", "").strip().upper()
                if uf == "CE":
                    try:
                        turno = int(r.get("NR_TURNO", 1))
                        cd_mun = r.get("CD_MUNICIPIO", "").strip()
                        nm_mun = r.get("NM_MUNICIPIO", "").strip()
                        zona = int(r.get("NR_ZONA", 0))
                        secao = int(r.get("NR_SECAO", 0))
                        num_cand = int(r.get("NR_VOTAVEL", 0))
                        nome_cand = r.get("NM_VOTAVEL", "").strip()
                        votos = int(r.get("QT_VOTOS", 0))

                        batch.append((turno, cd_mun, nm_mun, zona, secao, num_cand, nome_cand, votos))
                        total_ce_rows += 1

                        if len(batch) >= 50000:
                            con.executemany("INSERT INTO votacao_presidente_2026 VALUES (?,?,?,?,?,?,?,?)", batch)
                            batch = []
                            print(f"    Linhas inseridas: {total_ce_rows:,}...", end="\r")
                    except Exception:
                        continue

    if batch:
        con.executemany("INSERT INTO votacao_presidente_2026 VALUES (?,?,?,?,?,?,?,?)", batch)

    print(f"\n[OK] Total de linhas de Presidente inseridas para o Ceará: {total_ce_rows:,} em {time.time()-t0:.1f}s!")

    # Índices para consultas instantâneas
    print("[*] Criando índices em votacao_presidente_2026...")
    con.execute("CREATE INDEX idx_pres_mun ON votacao_presidente_2026(cd_municipio)")
    con.execute("CREATE INDEX idx_pres_zs ON votacao_presidente_2026(nr_zona, nr_secao)")

    # Teste rápido
    res = con.execute("""
        SELECT nm_votavel, SUM(qt_votos) as total
        FROM votacao_presidente_2026
        WHERE nr_turno = 2 AND nr_votavel NOT IN (95, 96, 99)
        GROUP BY nm_votavel
        ORDER BY total DESC
    """).fetchall()
    print("[OK] Teste Ceará 2º Turno Presidencial:", res)

    con.close()

    # Limpeza do arquivo ZIP de 240MB para não ocupar espaço
    if os.path.exists(ZIP_PATH):
        os.remove(ZIP_PATH)
        print(f"[OK] {ZIP_PATH} removido para poupar espaço local.")

if __name__ == "__main__":
    download_zip()
    ingest_ceara_presidente()
