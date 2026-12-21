import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('scripts/new_template.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

duelo_idx = [i for i, l in enumerate(lines) if 'id="duelo"' in l][0]
eleitos_idx = [i for i, l in enumerate(lines) if 'id="eleitos"' in l][0]
print("=== FULL DUELO SECTION ===")
print("".join(lines[duelo_idx:eleitos_idx]))
