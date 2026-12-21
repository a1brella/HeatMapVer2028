import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('scripts/new_template.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("".join(lines[1915:2045]))
