import re

with open('scripts/new_template.py', 'r', encoding='utf-8') as f:
    text = f.read()

sections = re.findall(r'<section[^>]*id=["\']([^"\']+)["\']', text)
print("Sections with IDs:", sections)

headers = re.findall(r'<h[1-4][^>]*>(.*?)</h[1-4]>', text)
print("\nHeaders (first 20):")
for h in headers[:20]:
    clean = re.sub(r'<[^>]+>', '', h).strip()
    if clean:
        print(" -", clean)

funcs = re.findall(r'function\s+([a-zA-Z0-9_]+)\s*\(', text)
print("\nJS Functions:", funcs)
