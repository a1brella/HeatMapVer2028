with open('scripts/new_template.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re

# Find occurrences of Juazeiro or 34 or hardcoded numbers in the template
for m in re.finditer(r'(Juazeiro[^\n<"]*|34 Bairros|21 Vereadores|Glêdson[^\n<"]*|Fernando[^\n<"]*)', text, re.IGNORECASE):
    # show line number
    line_no = text[:m.start()].count('\n') + 1
    print(f"Line {line_no}: {m.group(0)[:80]}")
