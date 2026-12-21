import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('scripts/build_rich_city_package.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("".join(lines[390:440]))
