import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('scripts/new_template.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("Lines 1700 to 2050:")
for i in range(1700, min(len(lines), 2051)):
    line = lines[i]
    if 'function ' in line:
        print(f"\n--- Line {i+1}: {line.strip()} ---")
    elif any(k in line for k in ['renderGrid34Bairros', 'renderBancadaEleita', 'renderMacrosetoresCards', 'initMap']):
        print(f"L{i+1}: {line.strip()[:100]}")
