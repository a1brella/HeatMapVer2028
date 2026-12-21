import duckdb
import json
import re
import unicodedata

OFFICIAL_CEARA_MUNICIPIOS = [
    "Abaiara", "Acarape", "Acaraú", "Acopiara", "Aiuaba", "Alcântaras", "Altaneira", "Alto Santo", "Amontada", "Antonina do Norte",
    "Apuiarés", "Aquiraz", "Aracati", "Aracoiaba", "Ararendá", "Araripe", "Aratuba", "Arneiroz", "Assaré", "Aurora",
    "Baixio", "Banabuiú", "Barbalha", "Barreira", "Barro", "Barroquinha", "Baturité", "Beberibe", "Bela Cruz", "Boa Viagem",
    "Brejo Santo", "Camocim", "Campos Sales", "Canindé", "Capistrano", "Caridade", "Cariré", "Caririaçu", "Cariús", "Carnaubal",
    "Cascavel", "Catarina", "Catunda", "Caucaia", "Cedro", "Chaval", "Choró", "Chorozinho", "Coreaú", "Crateús",
    "Crato", "Croatá", "Cruz", "Deputado Irapuan Pinheiro", "Ereré", "Eusébio", "Farias Brito", "Forquilha", "Fortaleza", "Fortim",
    "Frecheirinha", "General Sampaio", "Graça", "Granja", "Granjeiro", "Groaíras", "Guaiúba", "Guaraciaba do Norte", "Guaramiranga", "Hidrolândia",
    "Horizonte", "Ibaretama", "Ibiapina", "Ibicuitinga", "Icapuí", "Icó", "Iguatu", "Independência", "Ipaporanga", "Ipaumirim",
    "Ipu", "Ipueiras", "Iracema", "Irauçuba", "Itaiçaba", "Itaitinga", "Itapagé", "Itapipoca", "Itapiúna", "Itarema",
    "Itatira", "Jaguaretama", "Jaguaribara", "Jaguaribe", "Jaguaruana", "Jardim", "Jati", "Jijoca de Jericoacoara", "Juazeiro do Norte", "Jucás",
    "Lavras da Mangabeira", "Limoeiro do Norte", "Madalena", "Maracanaú", "Maranguape", "Marco", "Martinópole", "Massapê", "Mauriti", "Meruoca",
    "Milagres", "Milhã", "Miraíma", "Missão Velha", "Mombaça", "Monsenhor Tabosa", "Morada Nova", "Moraújo", "Morrinhos", "Mucambo",
    "Mulungu", "Nova Olinda", "Nova Russas", "Novo Oriente", "Ocara", "Orós", "Pacajus", "Pacatuba", "Pacoti", "Pacujá",
    "Palhano", "Palmácia", "Paracuru", "Paraipaba", "Parambu", "Paramoti", "Pedra Branca", "Penaforte", "Pentecoste", "Pereiro",
    "Pindoretama", "Piquet Carneiro", "Pires Ferreira", "Poranga", "Porteiras", "Potengi", "Potiretama", "Quiterianópolis", "Quixadá", "Quixelô",
    "Quixeramobim", "Quixeré", "Redenção", "Reriutaba", "Russas", "Saboeiro", "Salitre", "Santa Quitéria", "Santana do Acaraú", "Santana do Cariri",
    "São Benedito", "São Gonçalo do Amarante", "São João do Jaguaribe", "São Luís do Curu", "Senador Pompeu", "Senador Sá", "Sobral", "Solonópole", "Tabuleiro do Norte", "Tamboril",
    "Tarrafas", "Tauá", "Tejuçuoca", "Tianguá", "Trairi", "Tururu", "Ubajara", "Umari", "Umirim", "Uruburetama",
    "Uruoca", "Varjota", "Várzea Alegre", "Viçosa do Ceará"
]

def clean_key(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^A-Za-z]', '', s).upper()
    return s

official_dict = {clean_key(m): m for m in OFFICIAL_CEARA_MUNICIPIOS}

# Specific manual overrides for DuckDB raw names with \ufffd
RAW_FIXES = {
    'ACARA\ufffd': 'Acaraú',
    'ALC\ufffdNTARAS': 'Alcântaras',
    'APUIAR\ufffdS': 'Apuiarés',
    'ARARIP\ufffd': 'Araripe',
    'ASSAR\ufffd': 'Assaré',
    'BANABUI\ufffd': 'Banabuiú',
    'BATURIT\ufffd': 'Baturité',
    'CAMOC\ufffdM': 'Camocim',
    'CANIND\ufffd': 'Canindé',
    'CARIRIA\ufffdU': 'Caririaçu',
    'CARI\ufffdS': 'Cariús',
    'CHOR\ufffd': 'Choró',
    'COREA\ufffd': 'Coreaú',
    'CRATE\ufffdS': 'Crateús',
    'CROAT\ufffd': 'Croatá',
    'ERER\ufffd': 'Ereré',
    'EUS\ufffdBIO': 'Eusébio',
    'GRA\ufffdA': 'Graça',
    'GROA\ufffdRAS': 'Groaíras',
    'GUAI\ufffdBA': 'Guaiúba',
    'HIDROL\ufffdNDIA': 'Hidrolândia',
    'ICAPU\ufffd': 'Icapuí',
    'IC\ufffd': 'Icó',
    'INDEPEND\ufffdNCIA': 'Independência',
    'IRAU\ufffdUBA': 'Irauçuba',
    'ITAI\ufffdABA': 'Itaiçaba',
    'ITAPAG\ufffd': 'Itapagé',
    'ITAPI\ufffdNA': 'Itapiúna',
    'JUC\ufffdS': 'Jucás',
    'MARACANA\ufffd': 'Maracanaú',
    'MARTIN\ufffdPOLE': 'Martinópole',
    'MASSAP\ufffd': 'Massapê',
    'MILH\ufffd': 'Milhã',
    'MIRA\ufffdMA': 'Miraíma',
    'MISS\ufffdO VELHA': 'Missão Velha',
    'MOMBA\ufffdA': 'Mombaça',
    'MORA\ufffdJO': 'Moraújo',
    'OR\ufffdS': 'Orós',
    'PACUJ\ufffd': 'Pacujá',
    'PALM\ufffdCIA': 'Palmácia',
    'QUITERIAN\ufffdPOLIS': 'Quiterianópolis',
    'QUIXAD\ufffd': 'Quixadá',
    'QUIXEL\ufffd': 'Quixelô',
    'QUIXER\ufffd': 'Quixeré',
    'REDEN\ufffd\ufffdO': 'Redenção',
    'REDEN\ufffdAO': 'Redenção',
    'REDEN\ufffdO': 'Redenção',
    'SANTA QUIT\ufffdRIA': 'Santa Quitéria',
    'SANTANA DO ACARA\ufffd': 'Santana do Acaraú',
    'S\ufffdO BENEDITO': 'São Benedito',
    'S\ufffdO GON\ufffdALO DO AMARANTE': 'São Gonçalo do Amarante',
    'S\ufffdO JO\ufffdO DO JAGUARIBE': 'São João do Jaguaribe',
    'S\ufffdO LU\ufffdS DO CURU': 'São Luís do Curu',
    'SENADOR S\ufffd': 'Senador Sá',
    'SOLON\ufffdPOLE': 'Solonópole',
    'SOLON\ufffdPOLE': 'Solonópole',
    'TAU\ufffd': 'Tauá',
    'TIANGU\ufffd': 'Tianguá',
    'TURURU': 'Tururu',
    'V\ufffdRZEA ALEGRE': 'Várzea Alegre',
    'VI\ufffdOSA DO CEAR\ufffd': 'Viçosa do Ceará'
}

con = duckdb.connect('data/ceara_eleicoes.duckdb')
rows = con.execute("""
    SELECT 
        l.cd_municipio,
        l.nm_municipio,
        COUNT(DISTINCT l.nr_local_votacao) as locais,
        COUNT(DISTINCT l.nr_secao) as secoes,
        SUM(l.qt_eleitores) as eleitores
    FROM locais_ce l
    GROUP BY l.cd_municipio, l.nm_municipio
    ORDER BY eleitores DESC
""").fetchall()

cities = []
for cd, raw_nome, locais, secoes, eleitores in rows:
    raw_upper = raw_nome.upper().strip()
    if raw_upper in RAW_FIXES:
        best_name = RAW_FIXES[raw_upper]
    else:
        k = clean_key(raw_nome)
        best_name = official_dict.get(k, raw_nome.title())

    cities.append({
        "cd": str(cd),
        "nome": best_name,
        "eleitores": int(eleitores),
        "locais": int(locais),
        "secoes": int(secoes)
    })

print(f"Total processed: {len(cities)}")
with open('outputs/ce/data/cities_index.json', 'w', encoding='utf-8') as f:
    json.dump(cities, f, ensure_ascii=False, indent=2)

# Verify zero corrupt names
corrupt = [c['nome'] for c in cities if '\ufffd' in c['nome'] or '' in c['nome']]
print("Any corrupt characters remaining?", corrupt)
print("Top 12 cities:")
for c in cities[:12]:
    print(f" - {c['nome']} ({c['cd']}): {c['eleitores']:,} eleitores")
