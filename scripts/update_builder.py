import os

with open('data/leaflet.min.css', 'r', encoding='utf-8') as f:
    leaflet_css = f.read()

with open('data/leaflet.min.js', 'r', encoding='utf-8') as f:
    leaflet_js = f.read()

with open('scripts/build_dashboard.py', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update generate_html signature and callers
code = code.replace("def generate_html(data):", "def generate_html(data, leaflet_css, leaflet_js):")
code = code.replace("html = generate_html(data)", "html = generate_html(data, leaflet_css, leaflet_js)")

# 2. In main(), read the files
main_old = '''    print("[*] Gerando HTML do Dashboard...")
    html = generate_html(data)'''

main_new = '''    print("[*] Lendo bibliotecas locais de mapas...")
    with open('data/leaflet.min.css', 'r', encoding='utf-8') as f:
        l_css = f.read()
    with open('data/leaflet.min.js', 'r', encoding='utf-8') as f:
        l_js = f.read()

    print("[*] Gerando HTML do Dashboard com Leaflet embutido...")
    html = generate_html(data, l_css, l_js)'''

code = code.replace(main_old, main_new)

# 3. Replace CDN links in HTML head with embedded {leaflet_css} and {leaflet_js}
cdn_links = '''  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>'''

embedded_tags = '''  <style>
/* Leaflet CSS Embedded */
{leaflet_css}
  </style>
  <script>
/* Leaflet JS Embedded */
{leaflet_js}
  </script>'''

code = code.replace(cdn_links, embedded_tags)

# 4. Ensure #map has explicit height and map.invalidateSize()
old_map_div = '<div id="map"></div>'
new_map_div = '<div id="map" style="height: 560px; width: 100%; min-height: 560px;"></div>'
code = code.replace(old_map_div, new_map_div)

# 5. In initMap, add invalidateSize and OSM fallback
old_init_end = '''      markersLayer = L.layerGroup().addTo(map);
      updateMarkers();
    }}'''

new_init_end = '''      const osmLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        subdomains: 'abc',
        attribution: '&copy; OpenStreetMap'
      });

      const baseMaps = {
        "🌙 Modo Escuro (CARTO)": darkLayer,
        "🗺️ Colorido (CARTO Voyager)": voyagerLayer,
        "☀️ Modo Claro (CARTO Positron)": positronLayer,
        "🌍 OpenStreetMap": osmLayer
      };
      L.control.layers(baseMaps, null, { position: 'topright' }).addTo(map);

      markersLayer = L.layerGroup().addTo(map);
      updateMarkers();

      // Forçar recálculo de dimensões do mapa após renderização
      setTimeout(() => {
        if (map) {
          map.invalidateSize();
          console.log("Map size invalidated successfully.");
        }
      }, 250);
    }}'''

# Replace the baseMaps block in initMap
import re
code = re.sub(r'const baseMaps = \{.*?\};\s*L\.control\.layers\(baseMaps, null, \{\s*position:\s*\'topright\'\s*\}\)\.addTo\(map\);\s*markersLayer = L\.layerGroup\(\)\.addTo\(map\);\s*updateMarkers\(\);\s*\}\}', new_init_end, code, flags=re.DOTALL)

with open('scripts/build_dashboard.py', 'w', encoding='utf-8') as f:
    f.write(code)

print("Updated build_dashboard.py with robust embedded map logic!")
