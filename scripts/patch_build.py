import re

path = 'scripts/build_dashboard.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

df_def = '''
# 22 DEPUTADOS FEDERAIS ELEITOS NO CEARA COM VOTOS EM JUAZEIRO
ELEITOS_DF_2026 = {
    2222,  # Andre Fernandes (PL)
    2555,  # Junior Mano / Giordanna Mano (PL)
    5511,  # Celio Studart (PSD)
    1515,  # Yury do Paredao / Eunicio Oliveira (MDB/PL)
    5533,  # Luiz Gastao (PSD)
    1333,  # Jose Airton Cirilo (PT)
    1234,  # Andre Figueiredo (PDT)
    4040,  # Idilvan Alencar (PDT)
    2299,  # Matheus Noronha (PL)
    4444,  # Moses Rodrigues (UNIAO)
    4445,  # Dayany Bittencourt (UNIAO)
    5588,  # Fernanda Pessoa (UNIAO)
    2277,  # Dr. Jaziel (PL)
    1322,  # Jose Guimaraes (PT) / Fernando Santana
    1222,  # Eduardo Bismarck (PDT)
    1200,  # Rogerio Monteiro (PDT)
    1111,  # AJ Albuquerque (PP)
    4455,  # Danilo Forte (UNIAO)
    5555,  # Domingos Neto (PSD)
    1313,  # Luizianne Lins (PT)
    1212,  # Mauro Benevides Filho (PDT)
    1500   # Eunicio Oliveira (MDB)
}
'''

if 'ELEITOS_DF_2026' not in content:
    target = '55888\n}'
    replacement = target + '\n' + df_def
    assert target in content, "Target for ELEITOS_DE_2026 not found"
    content = content.replace(target, replacement, 1)

content = content.replace('and len(geral_2026["df"]) < 30:', 'and len(geral_2026["df"]) < 60:')
content = content.replace('and len(geral_2026["de"]) < 60:', 'and len(geral_2026["de"]) < 90:')

return_target = '"eleitos_de": sorted(list(ELEITOS_DE_2026))\n    }'
if return_target in content:
    return_replacement = '"eleitos_de": sorted(list(ELEITOS_DE_2026)),\n        "eleitos_df": sorted(list(ELEITOS_DF_2026)),\n        "eleitos_sen": [400]\n    }'
    content = content.replace(return_target, return_replacement, 1)
else:
    # check crlf
    return_target_crlf = '"eleitos_de": sorted(list(ELEITOS_DE_2026))\r\n    }'
    if return_target_crlf in content:
        return_replacement = '"eleitos_de": sorted(list(ELEITOS_DE_2026)),\r\n        "eleitos_df": sorted(list(ELEITOS_DF_2026)),\r\n        "eleitos_sen": [400]\r\n    }'
        content = content.replace(return_target_crlf, return_replacement, 1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("[OK] scripts/build_dashboard.py patched successfully!")
