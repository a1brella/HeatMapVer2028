import json
import glob
import os

with open('outputs/ce/data/cities_index.json', 'r', encoding='utf-8') as f:
    cities = json.load(f)

city_name_map = {c['cd']: c['nome'] for c in cities}

count = 0
for filepath in glob.glob('outputs/ce/data/*_rich.json'):
    cd = os.path.basename(filepath).replace('_rich.json', '')
    if cd in city_name_map:
        clean_name = city_name_map[cd]
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if data.get('nm_municipio') != clean_name:
            data['nm_municipio'] = clean_name
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False)
            count += 1

print(f"[OK] Updated nm_municipio in {count} rich JSON files!")
