import duckdb
import time

con = duckdb.connect()
print("[*] Consultando Prefeito de Fortaleza 2024...")
t0 = time.time()
query = """
    SELECT 
        NM_VOTAVEL,
        NR_VOTAVEL,
        SUM(QT_VOTOS) as total_votos
    FROM read_csv('data/downloads/votacao_secao_2024_CE.csv', delim=';', encoding='latin-1', header=True)
    WHERE CD_MUNICIPIO = '13897' AND DS_CARGO = 'Prefeito' AND NR_TURNO = 1 AND NR_VOTAVEL NOT IN (95, 96, 99)
    GROUP BY NM_VOTAVEL, NR_VOTAVEL
    ORDER BY total_votos DESC
"""
df = con.execute(query).df()
print(f"[OK] Consulta concluída em {time.time()-t0:.2f}s:")
for idx, r in df.iterrows():
    print(f"  {r['NR_VOTAVEL']:>5} | {r['NM_VOTAVEL']:<35} | {int(r['total_votos']):>10,d} votos")
