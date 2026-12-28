"""python sheet.py VERSION MB : the page for IT as a PDF beside the installer, with the size and the checksum of the file that lies there"""
import hashlib, os, sys, fitz
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); V, APP = sys.argv[1:]; O = os.path.join(H, 'out'); m = os.path.join(O, 'ScreenPen-%s-x64.msi' % V); d = open(m, 'rb').read(); s = open(os.path.join(H, 'it-sheet.src.html'), encoding='utf-8').read()
for a, b in (('@V@', V), ('@MB@', '%.0f' % (len(d) / 2**20)), ('@APP@', APP), ('@SHA@', hashlib.sha256(d).hexdigest())): s = s.replace(a, b)
f = os.path.join(O, 'Screen Pen - sheet for IT.pdf')
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(); g.set_content(s)
    for z in (1, .96, .92, .88, .84):
        g.pdf(path=f, format='A4', print_background=True, scale=z, margin=dict(top='11mm', bottom='9mm', left='13mm', right='13mm')); q = fitz.open(f); n = len(q); q.close()
        if n == 1: break
    b.close()
print('sheet: %d page, scale %s, %s' % (n, z, f))
