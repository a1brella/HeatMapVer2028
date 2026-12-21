import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('scripts/new_template.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'function getCandidateColor' in l:
        print("".join(lines[i:i+45]))
        break
