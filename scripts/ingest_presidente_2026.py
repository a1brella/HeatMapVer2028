"""
Download e ingestão dos votos de Presidente em 2026 para Juazeiro do Norte (CE)
Fonte: TSE votacao_secao_2026_BR.zip
"""
import os
import io
import csv
import zipfile
import sqlite3
import urllib.request
import time

DOWNLOAD_DIR = os.path.join("data", "downloads")
DB_PATH = os.path.join("data", "juazeiro_eleicoes.db")
ZIP_URL = "https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_secao/votacao_secao_2026_BR.zip"
ZIP_PATH = os.path.join(DOWNLOAD_DIR, "votacao_secao_2026_BR.zip")

def download_file(url, local_path):
    if os.path.exists(local_path) and os.path.getsize(local_path) > 1024:
        print(f"[OK] Cache encontrado: {local_path} ({os.path.getsize(local_path)/(1024*1024):.1f} MB)")
        return
    print(f"[*] Baixando {url} -> {local_path}...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp, open(local_path, "wb") as f:
        total = int(resp.headers.get("Content-Length", 0))
        downloaded = 0
        chunk_size = 2 * 1024 * 1024 # 2MB
        last_t = time.time()
        while True:
            chunk = resp.read(chunk_size)
            if not chunk:
                break
            f.write(chunk)
            downloaded += len(chunk)
            if time.time() - last_t > 3 or downloaded == total:
                pct = (downloaded / total * 100) if total else 0
                print(f"    {downloaded/(1024*1024):.1f}MB / {total/(1024*1024):.1f}MB ({pct:.1f}%)")
                last_t = time.time()
    print(f"[OK] Download concluído: {local_path}")

def ingest_presidente(conn):
    print(f"[*] Processando dados de Presidente em {ZIP_PATH}...")
    cur = conn.cursor()
    
    # Remover registros anteriores de Presidente caso existam
    cur.execute("DELETE FROM votacao_secao_2026 WHERE ds_cargo = 'Presidente'")
    conn.commit()

    count = 0
    batch = []
    
    with zipfile.ZipFile(ZIP_PATH, 'r') as z:
        # Achar arquivo CSV interno
        csv_name = [n for n in z.namelist() if n.endswith('.csv')][0]
        print(f"    Lendo {csv_name} do arquivo zip...")
        with z.open(csv_name) as f:
            wrapper = io.TextIOWrapper(f, encoding="latin1")
            reader = csv.DictReader(wrapper, delimiter=";")
            for r in reader:
                uf = r.get("SG_UF", "").strip().upper()
                mun = r.get("NM_MUNICIPIO", "").strip().upper()
                if uf == "CE" and "JUAZEIRO DO NORTE" in mun:
                    batch.append((
                        int(r.get("ANO_ELEICAO", 2026)),
                        int(r.get("NR_TURNO", 1)),
                        uf,
                        r.get("CD_MUNICIPIO", "").strip(),
                        mun,
                        int(r.get("NR_ZONA", 0)),
                        int(r.get("NR_SECAO", 0)),
                        int(r.get("CD_CARGO", 1) or 1),
                        r.get("DS_CARGO", "Presidente").strip(),
                        int(r.get("NR_VOTAVEL", 0) or 0),
                        r.get("NM_VOTAVEL", "").strip(),
                        int(r.get("QT_VOTOS", 0) or 0),
                        int(r.get("NR_LOCAL_VOTACAO", 0) or 0),
                        r.get("NM_LOCAL_VOTACAO", "").strip()
                    ))
                    count += 1
                    if len(batch) >= 10000:
                        cur.executemany("INSERT INTO votacao_secao_2026 VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", batch)
                        batch = []
            if batch:
                cur.executemany("INSERT INTO votacao_secao_2026 VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", batch)
            conn.commit()

    print(f"[OK] Inseridos {count} registros de votação para Presidente em Juazeiro do Norte.")

def main():
    start = time.time()
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    download_file(ZIP_URL, ZIP_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    ingest_presidente(conn)
    
    # Resumo
    cur = conn.cursor()
    cur.execute("""
        SELECT nr_turno, nr_votavel, nm_votavel, SUM(qt_votos) as total
        FROM votacao_secao_2026
        WHERE ds_cargo = 'Presidente' AND nr_votavel NOT IN (95, 96, 99)
        GROUP BY nr_turno, nr_votavel, nm_votavel
        ORDER BY nr_turno, total DESC
    """)
    print("\n=== RESULTADO PRESIDENTE EM JUAZEIRO DO NORTE (2026) ===")
    for turno, num, nome, tot in cur.fetchall():
        print(f"Turno {turno} | {nome} ({num}): {tot:,} votos")
        
    conn.close()
    print(f"\n[SUCESSO] Processamento de Presidente finalizado em {time.time()-start:.1f}s!")

if __name__ == "__main__":
    main()
