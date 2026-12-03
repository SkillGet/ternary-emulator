import markdown
from weasyprint import HTML

with open('docs/grant/full.md', encoding='utf-8') as f:
    md = f.read()

html_body = markdown.markdown(md, extensions=['tables', 'fenced_code'])

html_full = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
body { font-family: sans-serif; margin: 2cm; font-size: 12pt; line-height: 1.5; }
h1 { color: #222; border-bottom: 2px solid #444; padding-bottom: 4px; }
h2 { color: #333; margin-top: 24px; }
table { border-collapse: collapse; width: 100%; margin: 12px 0; }
td, th { border: 1px solid #999; padding: 6px 10px; text-align: left; }
th { background: #eee; }
pre { background: #f4f4f4; padding: 10px; border-left: 3px solid #888; }
code { background: #f4f4f4; padding: 1px 4px; }
</style></head><body>
""" + html_body + """
</body></html>"""

HTML(string=html_full).write_pdf('grant-application.pdf')
print('PDF создан: grant-application.pdf')
