import duckdb
import os
import time

DB_PATH = "data/ceara_eleicoes.duckdb"
LOCAIS_CSV = "data/downloads/eleitorado_local_votacao_2024.csv"
VOT_2024_CSV = "data/downloads/votacao_secao_2024_CE.csv"
VOT_2026_CSV = "data/downloads/votacao_secao_2026_CE.csv"

def build_duckdb():
    print(f"[*] Criando banco DuckDB de alta performance: {DB_PATH}...")
    t_start = time.time()
    
    con = duckdb.connect(DB_PATH)
    con.execute("PRAGMA threads=4;")
    
    # 1. Tabela de Municípios e Locais de Votação (Ceará)
    print("[1/4] Ingerindo locais de votação e eleitorado (CE)...")
    t0 = time.time()
    con.execute(f"""
        CREATE OR REPLACE TABLE locais_ce AS
        SELECT 
            AA_ELEICAO as ano_eleicao,
            SG_UF as sg_uf,
            CD_MUNICIPIO as cd_municipio,
            NM_MUNICIPIO as nm_municipio,
            NR_ZONA as nr_zona,
            NR_SECAO as nr_secao,
            NR_LOCAL_VOTACAO as nr_local_votacao,
            NM_LOCAL_VOTACAO as nm_local_votacao,
            DS_ENDERECO as ds_endereco,
            NM_BAIRRO as nm_bairro,
            NR_CEP as nr_cep,
            TRY_CAST(REPLACE(CAST(NR_LATITUDE AS VARCHAR), ',', '.') AS DOUBLE) as lat,
            TRY_CAST(REPLACE(CAST(NR_LONGITUDE AS VARCHAR), ',', '.') AS DOUBLE) as lon,
            QT_ELEITOR_SECAO as qt_eleitores
        FROM read_csv('{LOCAIS_CSV}', delim=';', encoding='latin-1', header=True)
        WHERE SG_UF = 'CE' AND NR_TURNO = 1;
    """)
    print(f"  -> Concluído em {time.time()-t0:.2f}s ({con.execute('SELECT count(*) FROM locais_ce').fetchone()[0]:,} registros)")

    # 2. Tabela de Votação 2024 (Prefeito e Vereador)
    print("[2/4] Ingerindo votação por seção 2024 (CE)...")
    t0 = time.time()
    con.execute(f"""
        CREATE OR REPLACE TABLE votacao_2024 AS
        SELECT 
            CD_MUNICIPIO as cd_municipio,
            NM_MUNICIPIO as nm_municipio,
            NR_ZONA as nr_zona,
            NR_SECAO as nr_secao,
            NR_LOCAL_VOTACAO as nr_local_votacao,
            DS_CARGO as ds_cargo,
            NR_TURNO as nr_turno,
            NR_VOTAVEL as nr_votavel,
            NM_VOTAVEL as nm_votavel,
            QT_VOTOS as qt_votos
        FROM read_csv('{VOT_2024_CSV}', delim=';', encoding='latin-1', header=True)
        WHERE NR_VOTAVEL NOT IN (95, 96, 99);
    """)
    print(f"  -> Concluído em {time.time()-t0:.2f}s ({con.execute('SELECT count(*) FROM votacao_2024').fetchone()[0]:,} registros)")

    # 3. Tabela de Votação 2026/2022 (Presidente, Governador, Senador, Deputados)
    print("[3/4] Ingerindo votação por seção 2026/2022 (CE)...")
    t0 = time.time()
    con.execute(f"""
        CREATE OR REPLACE TABLE votacao_2026 AS
        SELECT 
            CD_MUNICIPIO as cd_municipio,
            NM_MUNICIPIO as nm_municipio,
            NR_ZONA as nr_zona,
            NR_SECAO as nr_secao,
            NR_LOCAL_VOTACAO as nr_local_votacao,
            DS_CARGO as ds_cargo,
            NR_TURNO as nr_turno,
            NR_VOTAVEL as nr_votavel,
            NM_VOTAVEL as nm_votavel,
            QT_VOTOS as qt_votos
        FROM read_csv('{VOT_2026_CSV}', delim=';', encoding='latin-1', header=True)
        WHERE NR_VOTAVEL NOT IN (95, 96, 99);
    """)
    print(f"  -> Concluído em {time.time()-t0:.2f}s ({con.execute('SELECT count(*) FROM votacao_2026').fetchone()[0]:,} registros)")

    # 4. Criando Índices para consultas instantâneas
    print("[4/4] Otimizando índices por município e seção...")
    con.execute("CREATE INDEX IF NOT EXISTS idx_locais_muni ON locais_ce(cd_municipio);")
    con.execute("CREATE INDEX IF NOT EXISTS idx_vot24_muni ON votacao_2024(cd_municipio, ds_cargo);")
    con.execute("CREATE INDEX IF NOT EXISTS idx_vot26_muni ON votacao_2026(cd_municipio, ds_cargo);")
    
    con.close()
    
    size_mb = os.path.getsize(DB_PATH) / (1024*1024)
    print(f"\n[SUCESSO] Base DuckDB do Ceará construída em {time.time()-t_start:.1f}s!")
    print(f"Arquivo gerado: {DB_PATH} ({size_mb:.1f} MB)")

if __name__ == '__main__':
    build_duckdb()
