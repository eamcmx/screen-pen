"""The squared page of the screen pen as a PDF: vector lines, one PDF page as large as the writing (A4 landscape at least), squares of 5 mm."""
import ctypes as C, os, time, uuid, zlib
SQ = 40                      # one square, in units of the page
GRID = (226, 233, 243)       # its very light blue
PT = 72 / 25.4 * 5 / SQ      # points per unit: a square is 5 mm on paper
def known(i, name):
    """a folder of the user as Windows knows it, also when it was moved, for example into OneDrive"""
    p = C.c_wchar_p(); C.windll.shell32.SHGetKnownFolderPath(C.byref((C.c_byte * 16).from_buffer_copy(uuid.UUID(i).bytes_le)), 0, None, C.byref(p)); return p.value or os.path.join(os.path.expanduser('~'), name)
FOLDER = os.path.join(known('FDD39AD0-238F-46AF-ADB4-6C85480369C7', 'Documents'), 'Whiteboard')
def area(ink):
    """the part of the page that the PDF shows: from the top left corner to the last ink and one square more, never less than A4 landscape"""
    x0 = y0 = 0; x1 = max(q[0] + s['w'] for s in ink for q in s['p']); y1 = max(q[1] + s['w'] for s in ink for q in s['p'])
    x1, y1 = (x1 // SQ + 2) * SQ, (y1 // SQ + 2) * SQ; return x0, y0, max(x1 - x0, 841.9 / PT), max(y1 - y0, 595.3 / PT)
def pdf(ink, col):
    x0, y0, w, h = area(ink); k = min(PT, 14400 / w, 14400 / h); X = lambda x: '%.2f' % ((x - x0) * k); Y = lambda y: '%.2f' % ((y0 + h - y) * k); rgb = lambda c: '%.3f %.3f %.3f RG' % tuple(v / 255 for v in c)   # 14400 points is the largest page a PDF may have
    o = [rgb(GRID), '0.5 w']; n = 0
    while n <= w: o.append('%s 0 m %s %.2f l' % (X(x0 + n), X(x0 + n), h * k)); n += SQ
    n = 0
    while n <= h: o.append('0 %s m %.2f %s l' % (Y(y0 + n), w * k, Y(y0 + n))); n += SQ
    o.append('S 1 J 1 j'); c = lw = None
    for s in ink:
        if s['c'] != c: c = s['c']; o.append(rgb(col[c]))
        for i, b in enumerate(s['p']):
            a = s['p'][max(0, i - 1)]; v = '%.2f' % (s['w'] * (.5 + b[2]) * k)
            if v != lw: lw = v; o.append(v + ' w')
            o.append('%s %s m %s %s l S' % (X(a[0]), Y(a[1]), X(b[0]), Y(b[1])))
    z = zlib.compress('\n'.join(o).encode()); P = [b'<</Type/Catalog/Pages 2 0 R>>', b'<</Type/Pages/Kids[3 0 R]/Count 1>>', b'<</Type/Page/Parent 2 0 R/MediaBox[0 0 %.2f %.2f]/Resources<<>>/Contents 4 0 R>>' % (w * k, h * k), b'<</Length %d/Filter/FlateDecode>>stream\n' % len(z) + z + b'\nendstream']
    f = b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'; at = []
    for i, q in enumerate(P): at.append(len(f)); f += b'%d 0 obj' % (i + 1) + q + b'\nendobj\n'
    return f + b'xref\n0 5\n0000000000 65535 f \n' + b''.join(b'%010d 00000 n \n' % a for a in at) + b'trailer<</Size 5/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n' % len(f)
def save(ink, col, folder=None):
    """writes a new file, never over an older one, and returns its path"""
    folder = folder or FOLDER; os.makedirs(folder, exist_ok=True); t = time.strftime('Page %Y-%m-%d %H.%M.%S'); n = 1; p = os.path.join(folder, t + '.pdf')
    while os.path.exists(p): n += 1; p = os.path.join(folder, '%s (%d).pdf' % (t, n))
    d = pdf(ink, col)
    with open(p, 'xb') as f: f.write(d)
    return p
