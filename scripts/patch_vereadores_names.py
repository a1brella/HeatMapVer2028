import re

path = 'scripts/build_dashboard.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add imports if not present
imports_add = 'import zipfile\nimport csv\nimport io\n'
if 'import zipfile' not in content:
    content = imports_add + content

# 2. Add VEREADORES_INFO loader and VEREADORES_OVERRIDE before format_cand
cand_loader_code = '''
# ==============================================================================
# CARREGAMENTO DE CANDIDATOS A VEREADOR DE JUAZEIRO DO NORTE (TSE ELEIÇÕES 2024)
# ==============================================================================
VEREADORES_INFO = {}
try:
    _base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    _cand_zip = os.path.join(_base_dir, 'data', 'downloads', 'consulta_cand_2024.zip')
    if os.path.exists(_cand_zip):
        with zipfile.ZipFile(_cand_zip) as _z:
            with _z.open('consulta_cand_2024_CE.csv') as _raw:
                _f = io.TextIOWrapper(_raw, encoding='latin-1')
                _reader = csv.DictReader(_f, delimiter=';')
                for _r in _reader:
                    if 'JUAZEIRO DO NORTE' in _r.get('NM_UE', '').upper() and _r.get('DS_CARGO', '').upper() == 'VEREADOR':
                        try:
                            _num = int(_r['NR_CANDIDATO'])
                            _urna = clean_name(_r.get('NM_URNA_CANDIDATO', '')).strip()
                            _comp = clean_name(_r.get('NM_CANDIDATO', '')).strip()
                            _part = _r.get('SG_PARTIDO', '').strip()
                            VEREADORES_INFO[_num] = (_urna, _comp, _part)
                        except:
                            pass
except Exception as _e:
    print(f"[WARN] Erro ao carregar consulta_cand_2024: {_e}")

# Apelidos / Nomes de Urna consagrados na política local de Juazeiro do Norte
VEREADORES_OVERRIDE = {
    45555: ('LUCÃO', 'JOSÉ LUCAS ALVES FERREIRA', 'PSDB'),
    36222: ('FELIPE MIKAEL', 'FELIPE MIKAEL VASQUES MONTEIRO', 'AGIR'),
    55789: ('DR. BENJAMIM', 'FRANCISCO BENJAMIM DE MOURA', 'PSD'),
}
'''

# 3. Replace format_cand function
old_format_cand = '''def format_cand(num, nome):
    name = clean_name(nome)
    try:
        prefix = int(str(num)[:2]) if len(str(num)) >= 2 else int(num)
        sigla = PARTY_MAP.get(prefix, '')
        if sigla and not name.endswith(f"– {sigla}") and not name.endswith(f"- {sigla}"):
            return f"{name} – {sigla}"
    except:
        pass
    return name'''

new_format_cand = '''def format_cand(num, nome, cargo=None):
    # Formatação solicitada para Vereadores: NOME PELO QUAL É CONHECIDO (NOME COMPLETO) – SIGLA
    if cargo == "Vereador" or (cargo is None and len(str(num)) == 5):
        urna, comp, part = None, None, None
        if num in VEREADORES_OVERRIDE:
            urna, comp, part = VEREADORES_OVERRIDE[num]
        elif num in VEREADORES_INFO:
            urna, comp, part = VEREADORES_INFO[num]

        if urna and comp:
            if not part:
                prefix = int(str(num)[:2]) if len(str(num)) >= 2 else int(num)
                part = PARTY_MAP.get(prefix, '')
            sigla_str = f" – {part}" if part else ""
            if urna.upper() != comp.upper():
                return f"{urna} ({comp}){sigla_str}"
            else:
                return f"{comp}{sigla_str}"

    name = clean_name(nome)
    try:
        prefix = int(str(num)[:2]) if len(str(num)) >= 2 else int(num)
        sigla = PARTY_MAP.get(prefix, '')
        if sigla and not name.endswith(f"– {sigla}") and not name.endswith(f"- {sigla}"):
            return f"{name} – {sigla}"
    except:
        pass
    return name'''

if old_format_cand in content:
    content = content.replace(old_format_cand, cand_loader_code + '\n' + new_format_cand, 1)
else:
    # Try finding def format_cand and replace until next def or comment
    fc_start = content.find('def format_cand')
    fc_end = content.find('# 21 VEREADORES ELEITOS', fc_start)
    content = content[:fc_start] + cand_loader_code + '\n' + new_format_cand + '\n\n' + content[fc_end:]

# 4. Update calls to format_cand in build_data to pass cargo
content = content.replace('c_name = format_cand(num, nome)', 'c_name = format_cand(num, nome, cargo)')

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("[OK] scripts/build_dashboard.py patched with candidate nickname formatting!")
