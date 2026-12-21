import duckdb

con = duckdb.connect()
print("[*] Lendo eleitorado_local_votacao_2024.csv com DuckDB...")
query = """
    SELECT 
        CD_MUNICIPIO, 
        NM_MUNICIPIO, 
        COUNT(DISTINCT NR_LOCAL_VOTACAO) as qtd_colegios,
        COUNT(DISTINCT NR_SECAO) as qtd_secoes,
        SUM(QT_ELEITOR_SECAO) as total_eleitores
    FROM read_csv('data/downloads/eleitorado_local_votacao_2024.csv', delim=';', encoding='latin-1', header=True, all_varchar=False)
    WHERE SG_UF = 'CE'
    GROUP BY CD_MUNICIPIO, NM_MUNICIPIO
    ORDER BY total_eleitores DESC
"""
df = con.execute(query).df()
print(f"[OK] Total de municípios no Ceará: {len(df)}")
print("\n--- TOP 20 MAIORES MUNICÍPIOS DO CEARÁ ---")
for idx, r in df.head(20).iterrows():
    print(f"#{idx+1:02d} | Cód: {r['CD_MUNICIPIO']} | {r['NM_MUNICIPIO']:<25} | {int(r['total_eleitores']):>10,d} eleitores | {int(r['qtd_colegios']):>4d} escolas | {int(r['qtd_secoes']):>5d} seções")
