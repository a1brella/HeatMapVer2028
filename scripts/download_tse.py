"""
Pipeline de extração e tratamento de dados eleitorais do TSE para Juazeiro do Norte (CE)
Eleições 2024 (Vereador/Prefeito) e 2026 (Geral)
"""
import os
import sys
import io
import csv
import zipfile
import sqlite3
import urllib.request
import time

DOWNLOAD_DIR = os.path.join("data", "downloads")
DB_PATH = os.path.join("data", "juazeiro_eleicoes.db")
OUTPUTS_DIR = "outputs"

os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUTS_DIR, exist_ok=True)

TSE_URLS = {
    "locais_2024": {
        "url": "https://cdn.tse.jus.br/estatistica/sead/odsele/eleitorado_locais_votacao/eleitorado_local_votacao_2024.zip",
        "zip_name": "eleitorado_local_votacao_2024.zip",
        "target_file": "eleitorado_local_votacao_2024.csv"
    },
    "secao_2024": {
        "url": "https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_secao/votacao_secao_2024_CE.zip",
        "zip_name": "votacao_secao_2024_CE.zip",
        "target_file": "votacao_secao_2024_CE.csv"
    },
    "secao_2026": {
        "url": "https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_secao/votacao_secao_2026_CE.zip",
        "zip_name": "votacao_secao_2026_CE.zip",
        "target_file": "votacao_secao_2026_CE.csv"
    }
}

def download_file(url, local_path):
    if os.path.exists(local_path) and os.path.getsize(local_path) > 1024:
        print(f"[OK] Cache encontrado: {local_path} ({os.path.getsize(local_path)/(1024*1024):.1f} MB)")
        return
    
    print(f"[*] Baixando {url} -> {local_path}...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp, open(local_path, "wb") as f:
        total = int(resp.headers.get("Content-Length", 0))
        downloaded = 0
        chunk_size = 1024 * 1024  # 1MB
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

def process_locais_votacao(conn):
    zip_path = os.path.join(DOWNLOAD_DIR, TSE_URLS["locais_2024"]["zip_name"])
    target = TSE_URLS["locais_2024"]["target_file"]
    print(f"[*] Processando locais de votação de Juazeiro do Norte ({target})...")
    
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS locais_votacao")
    cur.execute("""
        CREATE TABLE locais_votacao (
            ano_eleicao INTEGER,
            sg_uf TEXT,
            cd_municipio TEXT,
            nm_municipio TEXT,
            nr_zona INTEGER,
            nr_secao INTEGER,
            nr_local_votacao INTEGER,
            nm_local_votacao TEXT,
            ds_endereco TEXT,
            nm_bairro TEXT,
            nr_cep TEXT,
            nr_latitude TEXT,
            nr_longitude TEXT,
            qt_eleitor_secao INTEGER
        )
    """)
    
    count = 0
    rows_to_insert = []
    with zipfile.ZipFile(zip_path, 'r') as z:
        with z.open(target) as f:
            wrapper = io.TextIOWrapper(f, encoding="latin1")
            reader = csv.DictReader(wrapper, delimiter=";")
            for r in reader:
                uf = r.get("SG_UF", "").strip().upper()
                mun = r.get("NM_MUNICIPIO", "").strip().upper()
                if uf == "CE" and "JUAZEIRO DO NORTE" in mun:
                    rows_to_insert.append((
                        int(r.get("AA_ELEICAO", 2024)),
                        uf,
                        r.get("CD_MUNICIPIO", "").strip(),
                        mun,
                        int(r.get("NR_ZONA", 0)),
                        int(r.get("NR_SECAO", 0)),
                        int(r.get("NR_LOCAL_VOTACAO", 0) or 0),
                        r.get("NM_LOCAL_VOTACAO", "").strip(),
                        r.get("DS_ENDERECO", "").strip(),
                        r.get("NM_BAIRRO", "").strip(),
                        r.get("NR_CEP", "").strip(),
                        r.get("NR_LATITUDE", "").strip(),
                        r.get("NR_LONGITUDE", "").strip(),
                        int(r.get("QT_ELEITOR_SECAO", 0) or 0)
                    ))
                    count += 1
            cur.executemany("""
                INSERT INTO locais_votacao VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, rows_to_insert)
            conn.commit()
    
    print(f"[OK] Inseridas {count} seções cadastradas com bairro e escola para Juazeiro do Norte.")

def process_votacao_secao(conn, config_key, table_name, year):
    zip_path = os.path.join(DOWNLOAD_DIR, TSE_URLS[config_key]["zip_name"])
    target = TSE_URLS[config_key]["target_file"]
    print(f"[*] Processando votação por seção {year} para Juazeiro do Norte ({target})...")
    
    cur = conn.cursor()
    cur.execute(f"DROP TABLE IF EXISTS {table_name}")
    cur.execute(f"""
        CREATE TABLE {table_name} (
            ano_eleicao INTEGER,
            nr_turno INTEGER,
            sg_uf TEXT,
            cd_municipio TEXT,
            nm_municipio TEXT,
            nr_zona INTEGER,
            nr_secao INTEGER,
            cd_cargo INTEGER,
            ds_cargo TEXT,
            nr_votavel INTEGER,
            nm_votavel TEXT,
            qt_votos INTEGER,
            nr_local_votacao INTEGER,
            nm_local_votacao TEXT
        )
    """)
    
    count = 0
    batch = []
    with zipfile.ZipFile(zip_path, 'r') as z:
        with z.open(target) as f:
            wrapper = io.TextIOWrapper(f, encoding="latin1")
            reader = csv.DictReader(wrapper, delimiter=";")
            for r in reader:
                mun = r.get("NM_MUNICIPIO", "").strip().upper()
                if "JUAZEIRO DO NORTE" in mun:
                    batch.append((
                        int(r.get("ANO_ELEICAO", year)),
                        int(r.get("NR_TURNO", 1)),
                        r.get("SG_UF", "").strip().upper(),
                        r.get("CD_MUNICIPIO", "").strip(),
                        mun,
                        int(r.get("NR_ZONA", 0)),
                        int(r.get("NR_SECAO", 0)),
                        int(r.get("CD_CARGO", 0) or 0),
                        r.get("DS_CARGO", "").strip(),
                        int(r.get("NR_VOTAVEL", 0) or 0),
                        r.get("NM_VOTAVEL", "").strip(),
                        int(r.get("QT_VOTOS", 0) or 0),
                        int(r.get("NR_LOCAL_VOTACAO", 0) or 0),
                        r.get("NM_LOCAL_VOTACAO", "").strip()
                    ))
                    count += 1
                    if len(batch) >= 10000:
                        cur.executemany(f"INSERT INTO {table_name} VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", batch)
                        batch = []
            if batch:
                cur.executemany(f"INSERT INTO {table_name} VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", batch)
            conn.commit()
    
    print(f"[OK] Inseridos {count} registros de votos em seções ({year}) para Juazeiro do Norte.")

def create_indexes_and_views(conn):
    print("[*] Criando índices e visões analíticas...")
    cur = conn.cursor()
    
    cur.execute("CREATE INDEX IF NOT EXISTS idx_locais_zs ON locais_votacao(nr_zona, nr_secao)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_locais_bairro ON locais_votacao(nm_bairro)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_v24_zs ON votacao_secao_2024(nr_zona, nr_secao)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_v24_cand ON votacao_secao_2024(ds_cargo, nr_votavel)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_v26_zs ON votacao_secao_2026(nr_zona, nr_secao)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_v26_cand ON votacao_secao_2026(ds_cargo, nr_votavel)")
    
    # 1. Visão 2024: Votos de Vereadores por Bairro
    cur.execute("DROP VIEW IF EXISTS vw_vereador_2024_por_bairro")
    cur.execute("""
        CREATE VIEW vw_vereador_2024_por_bairro AS
        SELECT 
            v.nr_votavel,
            v.nm_votavel,
            COALESCE(NULLIF(l.nm_bairro, ''), 'ZONA RURAL / NÃO INFORMADO') as nm_bairro,
            COUNT(DISTINCT v.nr_zona || '-' || v.nr_secao) as qtd_secoes,
            SUM(v.qt_votos) as total_votos_bairro
        FROM votacao_secao_2024 v
        LEFT JOIN locais_votacao l 
            ON v.nr_zona = l.nr_zona AND v.nr_secao = l.nr_secao
        WHERE v.ds_cargo = 'Vereador' AND v.nr_votavel NOT IN (95, 96, 99)
        GROUP BY v.nr_votavel, v.nm_votavel, nm_bairro
    """)

    # 2. Visão 2024: Votos de Vereadores por Local de Votação (Colégio / Escola)
    cur.execute("DROP VIEW IF EXISTS vw_vereador_2024_por_escola")
    cur.execute("""
        CREATE VIEW vw_vereador_2024_por_escola AS
        SELECT 
            v.nr_votavel,
            v.nm_votavel,
            v.nr_zona,
            COALESCE(NULLIF(l.nm_local_votacao, ''), v.nm_local_votacao) as nm_local_votacao,
            COALESCE(NULLIF(l.nm_bairro, ''), 'ZONA RURAL / NÃO INFORMADO') as nm_bairro,
            l.ds_endereco,
            SUM(v.qt_votos) as total_votos_escola
        FROM votacao_secao_2024 v
        LEFT JOIN locais_votacao l 
            ON v.nr_zona = l.nr_zona AND v.nr_secao = l.nr_secao
        WHERE v.ds_cargo = 'Vereador' AND v.nr_votavel NOT IN (95, 96, 99)
        GROUP BY v.nr_votavel, v.nm_votavel, v.nr_zona, nm_local_votacao, nm_bairro, l.ds_endereco
    """)

    # 3. Visão 2026: Votos por Cargo e Bairro
    cur.execute("DROP VIEW IF EXISTS vw_eleicao_2026_por_bairro")
    cur.execute("""
        CREATE VIEW vw_eleicao_2026_por_bairro AS
        SELECT 
            v.ds_cargo,
            v.nr_votavel,
            v.nm_votavel,
            COALESCE(NULLIF(l.nm_bairro, ''), 'ZONA RURAL / NÃO INFORMADO') as nm_bairro,
            SUM(v.qt_votos) as total_votos_bairro
        FROM votacao_secao_2026 v
        LEFT JOIN locais_votacao l 
            ON v.nr_zona = l.nr_zona AND v.nr_secao = l.nr_secao
        WHERE v.nr_votavel NOT IN (95, 96, 99)
        GROUP BY v.ds_cargo, v.nr_votavel, v.nm_votavel, nm_bairro
    """)

    # 4. Resumo de Bairros de Juazeiro com total de eleitores
    cur.execute("DROP VIEW IF EXISTS vw_perfil_bairros")
    cur.execute("""
        CREATE VIEW vw_perfil_bairros AS
        SELECT 
            COALESCE(NULLIF(nm_bairro, ''), 'NÃO ESPECIFICADO') as nm_bairro,
            COUNT(DISTINCT nr_zona) as qtd_zonas,
            COUNT(DISTINCT nr_local_votacao) as qtd_locais,
            COUNT(DISTINCT nr_secao) as qtd_secoes,
            SUM(qt_eleitor_secao) as total_eleitores
        FROM locais_votacao
        GROUP BY nm_bairro
        ORDER BY total_eleitores DESC
    """)

    conn.commit()
    print("[OK] Índices e visões analíticas criadas com sucesso.")

def export_summary_reports(conn):
    print("[*] Gerando relatórios analíticos em CSV...")
    cur = conn.cursor()
    
    # 1. Bairros e Eleitorado
    cur.execute("SELECT * FROM vw_perfil_bairros")
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    fpath1 = os.path.join(OUTPUTS_DIR, "juazeiro_bairros_eleitorado.csv")
    with open(fpath1, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(cols)
        w.writerows(rows)
    print(f"[OK] Exportado: {fpath1} ({len(rows)} bairros mapeados)")

    # 2. Top 25 Vereadores e seus principais redutos (Bairros)
    cur.execute("""
        SELECT nr_votavel, nm_votavel, SUM(total_votos_bairro) as total_geral
        FROM vw_vereador_2024_por_bairro
        GROUP BY nr_votavel, nm_votavel
        ORDER BY total_geral DESC
        LIMIT 30
    """)
    top_vereadores = cur.fetchall()
    
    redutos_report = []
    for num, nome, tot in top_vereadores:
        cur.execute("""
            SELECT nm_bairro, total_votos_bairro, 
                   ROUND(total_votos_bairro * 100.0 / ?, 2) as pct_do_vereador
            FROM vw_vereador_2024_por_bairro
            WHERE nr_votavel = ?
            ORDER BY total_votos_bairro DESC
            LIMIT 5
        """, (tot, num))
        top_bairros = cur.fetchall()
        for b_nome, b_votos, b_pct in top_bairros:
            redutos_report.append((num, nome, tot, b_nome, b_votos, b_pct))
            
    fpath2 = os.path.join(OUTPUTS_DIR, "top_vereadores_redutos_bairros.csv")
    with open(fpath2, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["numero", "candidato", "total_votos_cidade", "bairro_reduto", "votos_no_bairro", "pct_dos_votos_do_candidato"])
        w.writerows(redutos_report)
    print(f"[OK] Exportado: {fpath2}")

    # 3. Consolidação 2026 em Juazeiro
    cur.execute("""
        SELECT ds_cargo, nr_votavel, nm_votavel, SUM(qt_votos) as total_cidade
        FROM votacao_secao_2026
        WHERE nr_votavel NOT IN (95, 96, 99)
        GROUP BY ds_cargo, nr_votavel, nm_votavel
        ORDER BY ds_cargo, total_cidade DESC
    """)
    rows_2026 = cur.fetchall()
    fpath3 = os.path.join(OUTPUTS_DIR, "juazeiro_votacao_2026_consolidado.csv")
    with open(fpath3, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["cargo", "numero", "candidato", "total_votos_juazeiro"])
        w.writerows(rows_2026)
    print(f"[OK] Exportado: {fpath3}")

def main():
    start = time.time()
    print("=== INICIANDO PIPELINE DE DADOS ELEITORAIS: JUAZEIRO DO NORTE ===")
    
    # 1. Download dos arquivos
    for key, cfg in TSE_URLS.items():
        dest = os.path.join(DOWNLOAD_DIR, cfg["zip_name"])
        download_file(cfg["url"], dest)
    
    # 2. Conectar ao SQLite
    conn = sqlite3.connect(DB_PATH)
    
    # 3. Processamento e Carga
    process_locais_votacao(conn)
    process_votacao_secao(conn, "secao_2024", "votacao_secao_2024", 2024)
    process_votacao_secao(conn, "secao_2026", "votacao_secao_2026", 2026)
    
    # 4. Criar Índices e Visões
    create_indexes_and_views(conn)
    
    # 5. Exportar Relatórios
    export_summary_reports(conn)
    
    conn.close()
    print(f"\n[SUCESSO] Pipeline finalizado em {time.time()-start:.1f}s!")
    print(f"Banco SQLite pronto em: {DB_PATH}")

if __name__ == "__main__":
    main()
