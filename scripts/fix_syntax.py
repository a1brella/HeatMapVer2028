with open('scripts/build_dashboard.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
for l in lines:
    if 'elRank.textContent' in l:
        new_lines.append('        elRank.textContent = rank + "º mais votado";\n')
    else:
        new_lines.append(l)

with open('scripts/build_dashboard.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('Fixed elRank line in scripts/build_dashboard.py')
