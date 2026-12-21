with open('scripts/build_dashboard.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
for l in lines:
    if 'html = generate_html(data, leaflet_css, leaflet_js)' in l:
        new_lines.append("    with open('data/leaflet.min.css', 'r', encoding='utf-8') as f_c:\n")
        new_lines.append("        l_css = f_c.read()\n")
        new_lines.append("    with open('data/leaflet.min.js', 'r', encoding='utf-8') as f_j:\n")
        new_lines.append("        l_js = f_j.read()\n")
        new_lines.append("    html = generate_html(data, l_css, l_js)\n")
    else:
        new_lines.append(l)

with open('scripts/build_dashboard.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('Patched build_dashboard.py successfully!')
