import os

with open('data/leaflet.min.css', 'r', encoding='utf-8') as f:
    leaflet_css = f.read()

with open('data/leaflet.min.js', 'r', encoding='utf-8') as f:
    leaflet_js = f.read()

with open('scripts/build_dashboard.py', 'r', encoding='utf-8') as f:
    code = f.read()

# Replace external leaflet links with inlined css and js or local files
old_links = '''  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>'''

# We will inline them inside <style> and <script>
replacement = '''  <style>
/* Leaflet CSS embedded */
''' + leaflet_css + '''
  </style>
  <script>
/* Leaflet JS embedded */
''' + leaflet_js + '''
  </script>'''

if old_links in code:
    code = code.replace(old_links, replacement)
    with open('scripts/build_dashboard.py', 'w', encoding='utf-8') as f:
        f.write(code)
    print('Successfully inlined Leaflet into scripts/build_dashboard.py!')
else:
    print('Warning: old_links not found in code')
