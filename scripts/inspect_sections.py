import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('scripts/new_template.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Inspect duelo section
duelo_idx = [i for i, l in enumerate(lines) if 'id="duelo"' in l][0]
print("=== DUELO SECTION ===")
print("".join(lines[duelo_idx:duelo_idx+80]))

# Inspect eleitos section
eleitos_idx = [i for i, l in enumerate(lines) if 'id="eleitos"' in l][0]
print("=== ELEITOS SECTION ===")
print("".join(lines[eleitos_idx:eleitos_idx+60]))

# Inspect macrosetores section
macro_idx = [i for i, l in enumerate(lines) if 'id="macrosetores"' in l][0]
print("=== MACROSETORES SECTION ===")
print("".join(lines[macro_idx:macro_idx+50]))
