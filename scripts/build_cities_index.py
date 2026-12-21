import json

def fix_muni_name(name):
    fixes = {
        'Maracana': 'Maracanaú',
        'Acara': 'Acaraú',
        'Crates': 'Crateús',
        'Icapu': 'Icapuí',
        'Ibiapina': 'Ibiapina',
        'Itapipoca': 'Itapipoca',
        'Itapina': 'Itapiúna',
        'Ipaumirim': 'Ipaumirim',
        'Guaraciaba Do Norte': 'Guaraciaba do Norte',
        'Juazeiro Do Norte': 'Juazeiro do Norte',
        'Limoeiro Do Norte': 'Limoeiro do Norte',
        'Misso Velha': 'Missão Velha',
        'Mombaa': 'Mombaça',
        'Morada Nova': 'Morada Nova',
        'Nova Russas': 'Nova Russas',
        'Pacajus': 'Pacajus',
        'Pacatuba': 'Pacatuba',
        'Quixad': 'Quixadá',
        'Quixeramobim': 'Quixeramobim',
        'Russas': 'Russas',
        'Santa Quitria': 'Santa Quitéria',
        'So Benedito': 'São Benedito',
        'So Gonalo Do Amarante': 'São Gonçalo do Amarante',
        'Senador Pompeu': 'Senador Pompeu',
        'Sobral': 'Sobral',
        'Tau': 'Tauá',
        'Tiangu': 'Tianguá',
        'Trairi': 'Trairi',
        'Ubajara': 'Ubajara',
        'Varjota': 'Varjota',
        'Viosa Do Cear': 'Viçosa do Ceará'
    }
    for k, v in fixes.items():
        if k.lower() in name.lower() or name == k:
            return v
    # Generic replacement
    return (name.replace('', 'a')
                .replace(' Do ', ' do ')
                .replace(' Da ', ' da ')
                .replace(' De ', ' de ')
                .replace(' Dos ', ' dos ')
                .replace(' Das ', ' das ')
                .strip())

with open('outputs/ce/data/ceara_macro.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

cities_list = []
for m in d['municipios']:
    fixed_name = fix_muni_name(m['nome'])
    cities_list.append({
        'cd': str(m['cd']),
        'nome': fixed_name,
        'eleitores': m['eleitores'],
        'locais': m['locais'],
        'secoes': m['secoes']
    })

cities_list.sort(key=lambda x: -x['eleitores'])
print(f"Total processed cities: {len(cities_list)}")
print("Top 15 cities by eleitores:")
for c in cities_list[:15]:
    print(f" - {c['nome']} ({c['cd']}): {c['eleitores']:,} eleitores")

with open('outputs/ce/data/cities_index.json', 'w', encoding='utf-8') as f:
    json.dump(cities_list, f, ensure_ascii=False, indent=2)
print("Saved outputs/ce/data/cities_index.json successfully!")
