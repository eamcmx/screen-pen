"""python tests/test_screen_pen.py [OUT] : runs the screen pen on a hidden desktop, so nothing shows on the screen in use. The mouse is real window messages. Windows lets no program imitate pen messages (error 1002), so pen and finger are handed straight to the program, with made-up pressure and side button: a real S Pen is NOT tested here."""
import sys, os, time, tempfile, ctypes as C, numpy as np, fitz
from ctypes import wintypes as W
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.dirname(H)]
import desk; D = desk.Desk('kd_pen_test')
import screen_pen as P; from PIL import Image
O = sys.argv[1] if len(sys.argv) > 1 else None; bad = 0; u = P.u
def ok(t, v):
    global bad; bad += not v; print('ok   ' if v else 'WRONG', t)
u.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]; u.WindowFromPoint.argtypes = [W.POINT]; u.WindowFromPoint.restype = W.HWND
quit_ = []
def pump():
    m = W.MSG()
    while u.PeekMessageW(C.byref(m), None, 0, 0, 1):
        if m.message == 0x12: quit_.append(1); continue
        u.DispatchMessageW(C.byref(m))
print('screens', P.screens()); ok('sizes of the Windows pen records', (C.sizeof(P.PINFO), C.sizeof(P.PEN)) == (96, 120)); a = P.App(0); X, Y, WW, HH = a.sheet.x, a.sheet.y, a.sheet.w, a.sheet.ht
under = u.CreateWindowExW(0, 'Static', 'Octave', 0x90000000 | 0x100, X + 50, Y + 50, 900, 700, None, None, None, None); a.top(); pump()   # a program below the pen; 0x100: it takes clicks
top = lambda x, y: {a.sheet.h: 'pen', a.bar.h: 'bar', under: 'Octave'}.get(u.WindowFromPoint(W.POINT(X + x, Y + y)))
def post(h, m, w, x, y): u.PostMessageW(h, m, w, ((int(y) & 0xFFFF) << 16) | (int(x) & 0xFFFF)); pump()
def mline(x0, y0, x1, y1, n=10):
    post(a.sheet.h, 0x201, 1, x0, y0); [post(a.sheet.h, 0x200, 1, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(1, n + 1)]; post(a.sheet.h, 0x202, 0, x1, y1)
now = {}; P.pointer = lambda i: now[i]
def ptr(m, i, kind, x, y, p=None, er=False, h=None): now[i] = (kind, X + int(x), Y + int(y), p, er); a.proc(h or a.sheet.h, m, i | ((4 if m != 0x247 else 0) << 16), 0); pump()
def pline(kind, x0, y0, x1, y1, i=7, er=False, n=10):
    ptr(0x246, i, kind, x0, y0, .1, er); [ptr(0x245, i, kind, x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n, .1 + .09 * j, er) for j in range(1, n + 1)]; ptr(0x247, i, kind, x1, y1, 0, er)
def tap(name, kind='mouse'):
    j = next(i for i, r in enumerate(a.rows) if name in r); r = a.rows[j]; x, y = int((r.index(name) + .5) * a.bw / len(r)), j * a.rh + a.rh // 2
    if kind == 'mouse': post(a.bar.h, 0x201, 1, x, y); post(a.bar.h, 0x202, 0, x, y)
    else: q = (a.bar.x - X + x, a.bar.y - Y + y); ptr(0x246, 7, kind, *q, h=a.bar.h); ptr(0x247, 7, kind, *q, h=a.bar.h)
N = lambda: len(a.ink[a.page]); al = lambda x, y: int(a.sheet.a[y - 4:y + 5, x - 4:x + 5, 3].max())
ok('Write: the pen window catches the click', top(300, 300) == 'pen'); ok('the bar lies above it', top(a.bar.x - X + 20, a.bar.y - Y + 100) == 'bar')
mline(100, 100, 400, 100); ok('the mouse writes', N() == 1 and al(250, 100) > 200); pline('touch', 100, 130, 400, 130); ok('a finger writes while no pen was seen', N() == 2)
pline('pen', 100, 200, 400, 200); L = [p[2] for p in a.ink[0][-1]['p']]; ok('the pen writes, with pressure', N() == 3 and L[-1] - L[0] > .5 and al(300, 200) > 200)
ptr(0x246, 7, 'pen', 100, 260, .5); ptr(0x246, 9, 'touch', 500, 400); ptr(0x245, 7, 'pen', 300, 260, .5); ptr(0x245, 9, 'touch', 520, 410); ptr(0x247, 9, 'touch', 520, 410); ptr(0x247, 7, 'pen', 300, 260, 0); ok('a palm leaves no ink', N() == 4 and al(500, 400) <= 1 and al(200, 260) > 200)
tap('mode'); ok('Use: clicks reach the program below, the ink stays', not a.write and top(300, 300) == 'Octave' and al(250, 100) > 200); ok('also under a line of ink', top(250, 100) == 'Octave')
tap(2, 'pen'); ok('a colour goes back to writing', a.write and a.col == 2 and top(300, 300) == 'pen'); pline('pen', 100, 300, 400, 300); ok('in green', tuple(a.sheet.a[300, 300, :3]) == P.COL[2][::-1])
tap('Undo'); ok('Undo', N() == 4 and al(300, 300) <= 1); pline('pen', 250, 80, 250, 104, er=True); ok('the side button erases', N() == 3 and al(300, 100) <= 1); tap('Eraser'); pline('pen', 250, 190, 250, 210); ok('Eraser', N() == 2); tap('Eraser')
if O: Image.fromarray(a.sheet.a[..., [2, 1, 0, 3]].copy(), 'RGBA').save(O + '/ink.png'); Image.fromarray(a.bar.a[..., [2, 1, 0, 3]].copy(), 'RGBA').save(O + '/bar.png')
now_ = [100.]; a.clock = lambda: now_[0]; TMP = tempfile.mkdtemp(); a.folder = TMP; pic = lambda: a.sheet.a.copy(); red = lambda p: (p[..., 2].astype(int) - p[..., 0] > 100)
at = lambda: abs(a.ox - o[0]) + abs(a.oy - o[1]) < 1e-9   # back at the start, but for rounding
def fresh(what): v = pic(); a.draw(); ok(what, np.array_equal(v, a.sheet.a))
tap('Blank page'); g = pic(); lines = (g[..., 0] < 255).mean(); ok('Page: empty, white with very light squares', a.page == 1 and N() == 0 and .02 < lines < .08 and g[..., :3].min() >= 226 and g[..., 3].min() == 255); ok('the bar has room for zoom and Save PDF', a.bar.ht == a.rh * 19 and a.bar.y >= Y and a.bar.y + a.bar.ht <= Y + HH)
ok('it starts in the top left corner, with a line on both edges', (a.ox, a.oy, a.z) == (0, 0, 1) and g[:, 0, 0].max() < 255 and g[0, :, 0].max() < 255); a.view((400., 320.))
tap(1); pline('pen', 100, 300, 400, 300); tap('Blank page'); ok('and back to the program with its ink', a.page == 0 and N() == 2 and al(200, 260) > 200 and a.sheet.a[10, 10, 3] <= 1); tap('Blank page'); ok('the page keeps its ink', N() == 1 and red(a.sheet.a)[300, 250])
for i, w in enumerate(P.WID): tap('w%d' % i); mline(100, 400 + 60 * i, 400, 400 + 60 * i); t = red(a.sheet.a)[370 + 60 * i:430 + 60 * i, 250].sum(); ok('width %d gives a line of %d points' % (w, t), abs(t - w * a.f) <= 1.5 and a.ink[1][-1]['w'] == w)
fresh('a new drawing of the page is the same as what the pen left'); tap('w1')
# moving: finger, palm, wheel, right button
v = pic(); o = (a.ox, a.oy); pline('touch', 500, 300, 530, 340); ok('a finger just after the pen moves nothing', (a.ox, a.oy) == o); now_[0] += 5
pline('touch', 500, 300, 620, 240); ok('a finger moves ink and squares together', np.array_equal(v[60:300, 0:700], a.sheet.a[0:240, 120:820]) and N() == 5); fresh('also at the new edges'); pline('touch', 620, 240, 500, 300); ok('and back to the same place', np.array_equal(v, a.sheet.a))
ptr(0x246, 7, 'pen', 100, 700, .5); ptr(0x246, 9, 'touch', 500, 400); ptr(0x245, 9, 'touch', 600, 500); ptr(0x245, 7, 'pen', 300, 700, .5); ptr(0x247, 9, 'touch', 600, 500); ptr(0x247, 7, 'pen', 300, 700, 0); ok('a palm does not move the page while the pen writes', at() and N() == 6); now_[0] += 5
ptr(0x246, 9, 'touch', 500, 400); ptr(0x245, 9, 'touch', 540, 460); mv = not at(); now_[0] += .3; ptr(0x246, 7, 'pen', 100, 760, .5); ok('a palm that lands first: the pen puts the page back', mv and at()); ptr(0x245, 9, 'touch', 600, 500); ptr(0x245, 7, 'pen', 300, 760, .5); ptr(0x247, 7, 'pen', 300, 760, 0); ptr(0x247, 9, 'touch', 600, 500); ok('and writes', at() and N() == 7); now_[0] += 5
def wheel(d, k=0): u.PostMessageW(a.sheet.h, 0x20A, ((d & 0xFFFF) << 16) | k, ((Y + 300) << 16) | (X + 400)); pump()
wheel(-240); ok('the wheel moves it down', a.oy > o[1] + 100 and abs(a.ox - o[0]) < 1e-9); wheel(240); ok('and up again', abs(a.oy - o[1]) < 1e-6)
post(a.sheet.h, 0x204, 2, 600, 300); post(a.sheet.h, 0x200, 2, 700, 380); post(a.sheet.h, 0x205, 0, 700, 380); ok('the right mouse button moves it', abs(a.ox - o[0] + 100 / a.Z) < 1e-6 and N() == 7); a.view(o)
q0 = (a.ox + 400 / a.Z, a.oy + 300 / a.Z); wheel(120, 8); ok('Ctrl and wheel zoom about the mouse', a.z == 1.4 and abs(a.ox + 400 / a.Z - q0[0]) < 1e-6); wheel(-120, 8); ok('and back', a.z == 1 and abs(a.ox - o[0]) < 1e-6)
cor = lambda: (a.ox, a.oy) == (0, 0); a.view((0., 0.)); v = pic(); now_[0] += 5; pline('touch', 500, 300, 900, 600); wheel(240); wheel(240, 4); ok('corner: finger and wheel stop there, the picture stays', cor() and np.array_equal(v, a.sheet.a))
pline('touch', 500, 300, 437, 271); mv = a.ox > 0 and a.oy > 0; pline('touch', 300, 300, 900, 800); ok('away and too far back: exactly the corner again', mv and cor() and np.array_equal(v, a.sheet.a))
pline('touch', 500, 300, 400, 300); pline('touch', 500, 300, 460, 500); ok('along the upper edge it still moves sideways', a.oy == 0 and abs(a.ox * a.Z - 140) < 1e-6); fresh('and draws that right'); a.view((0., 0.))
wheel(-120, 8); s1 = cor() and a.z == .7; tap('+'); s2 = cor() and a.z == 1; tap('+'); s3 = cor() and a.z == 1.4; tap('-'); ok('minus and plus in the corner stay in the corner', s1 and s2 and s3 and cor())
wheel(120, 8); wheel(120, 8); s1 = a.ox > 0; pline('touch', 507, 301, 520, 312); fresh('zoomed in and moved: drawn right'); pline('touch', 100, 100, 1500, 1000); s2 = cor(); fresh('zoomed in, back in the corner'); wheel(-120, 8); wheel(-120, 8); ok('zoomed about the mouse, back to the corner', s1 and s2 and cor() and np.array_equal(v, a.sheet.a)); a.view(o)
pline('touch', 1500, 900, 200, 100); now_[0] += 5; pline('touch', 1500, 900, 200, 100); now_[0] += 5; ok('far away the page is empty', not red(a.sheet.a).any()); tap(3); pline('pen', 300, 300, 800, 700); far = a.ink[1][-1]['p'][0]; ok('the pen writes there too', far[0] > 2000 and N() == 8)
v = pic(); tap('See all'); c = a.sheet.a; ok('See all shows the page from its corner', cor()); ok('See all shows both places', red(c).any() and (c[..., 0].astype(int) - c[..., 2] > 100).any() and a.z < 1); (Image.fromarray(c[..., [2, 1, 0]].copy()).save(O + '/all.png') if O else 0); tap('See all'); ok('and goes back to where he was', np.array_equal(v, a.sheet.a))
tap('-'); ok('minus shows more', a.z == .7); tap('+'); ok('plus shows less', a.z == 1); a.view(o)
# Undo, Clear, PDF
k = N(); tap('Eraser'); now_[0] += 5; pline('pen', 250, 390, 250, 600); tap('Eraser'); e = N(); tap('Undo'); ok('Undo brings back what the eraser took (%d strokes)' % (k - e), e < k - 1 and N() == k); v = pic(); tap('Clear'); ok('Clear empties the page, and it starts in the corner', N() == 0 and cor()); tap('Undo'); ok('and Undo brings it back, at the same place', N() == k and np.array_equal(v, a.sheet.a))
tap('Save PDF'); F = os.listdir(TMP); ok('Save PDF writes one file', len(F) == 1 and F[0].endswith('.pdf') and not a.dirty); d = fitz.open(os.path.join(TMP, F[0])); ok('and says so on the screen', bool(u.IsWindowVisible(a.note.h)))
x0, y0, w, h = P.page_pdf.area(a.ink[1]); r = d[0].rect; kk = P.page_pdf.PT; ok('one PDF page with everything, squares of 5 mm (%.0f x %.0f mm)' % (r.width / 72 * 25.4, r.height / 72 * 25.4), len(d) == 1 and abs(r.width - w * kk) < 1 and abs(r.height - h * kk) < 1)
m = d[0].get_pixmap(matrix=fitz.Matrix(1 / kk, 1 / kk)); im = np.frombuffer(m.samples, np.uint8).reshape(m.height, m.width, m.n).astype(int); miss = 0
for st in a.ink[1]:
    b = st['p'][len(st['p']) // 2]; r_ = max(2, int(st['w'] * (.5 + b[2]) / 2)); q = im[int(b[1] - y0), int(b[0] - x0)]; miss += abs(q[:3] - np.array(P.COL[st['c']])).max() > 60
ok('every stroke is in the PDF at its place and in its colour', miss == 0)
wide = []
for st, w in zip(a.ink[1][1:5], P.WID): b = st['p'][5]; q = im[int(b[1] - y0) - 25:int(b[1] - y0) + 25, int(b[0] - x0)]; wide.append(int((q[:, 0] - q[:, 2] > 100).sum()))
ok('with its width %s' % wide, all(abs(x - w) <= 1.5 for x, w in zip(wide, P.WID)))
if O: m.save(O + '/pdf.png'); Image.fromarray(a.sheet.a[..., [2, 1, 0]].copy()).save(O + '/page.png'); Image.fromarray(a.bar.a[..., [2, 1, 0]].copy()).save(O + '/bar_page.png'); Image.fromarray(a.note.a[..., [2, 1, 0]].copy()).save(O + '/note.png')
d.close(); f = os.path.join(TMP, 'file'); open(f, 'w').close(); a.folder = f; a.dirty = True; tap('Close'); ok('Close stays open when the page cannot be saved', not quit_); a.folder = TMP; a.leaving = False
if len(P.screens()) > 1: q = [st['p'][:] for st in a.ink[1]]; a.to(a.no + 1); a.to(0); ok('another screen does not change the page', q == [st['p'] for st in a.ink[1]])
tap('mode'); ok('Use leaves the page', a.page == 0 and not a.write and top(300, 300) == 'Octave' and a.bar.ht == a.rh * 16); 
# Picture: a hidden desktop has no picture of its own, so the test hands in what the screen shows and looks at what the pen does around it
ALB = os.path.join(TMP, 'album'); a.album = ALB; seen = []
def fake(x, y, w, h): seen.append((x, y, w, h, bool(u.IsWindowVisible(a.bar.h)), bool(u.IsWindowVisible(a.note.h)), bool(u.IsWindowVisible(a.sheet.h)))); return Image.fromarray(a.sheet.a[..., [2, 1, 0]].copy())
a.grab = fake; ink = [len(a.ink[0]), len(a.ink[1])]; tap('Picture'); tap('Picture'); F = sorted(os.listdir(ALB)); ok('Picture: two taps, two files, none written over: %s' % F, len(F) == 2 and all(f.startswith('Whiteboard ') and f.endswith('.png') for f in F) and Image.open(os.path.join(ALB, F[0])).size == (WW, HH))
ok('the whole screen, with the ink, without bar and message', seen == [(X, Y, WW, HH, False, False, True)] * 2); ok('then the bar is back, and Use stays Use', bool(u.IsWindowVisible(a.bar.h)) and bool(u.IsWindowVisible(a.note.h)) and not a.write and ink == [len(a.ink[0]), len(a.ink[1])] and top(300, 300) == 'Octave')
def broken(*q): raise OSError('no picture')
a.grab = broken; tap('Picture'); ok('if the screen gives no picture, the bar comes back and it says so', bool(u.IsWindowVisible(a.bar.h)) and len(os.listdir(ALB)) == 2); a.grab = fake
post(a.bar.h, 0x201, 1, 20, 20); post(a.bar.h, 0x200, 1, 23, 21); post(a.bar.h, 0x202, 0, 23, 21); ok('a tap on the dots folds the bar to three buttons', a.small and a.bar.ht == a.rh * 3); tap('Picture', 'pen'); ok('Picture works on the small bar, with the pen', len(os.listdir(ALB)) == 3); (Image.fromarray(a.bar.a[..., [2, 1, 0]].copy()).save(O + '/bar_small.png') if O else 0)
post(a.bar.h, 0x201, 1, 20, 20); post(a.bar.h, 0x202, 0, 20, 20); ok('and another tap opens it', not a.small and a.bar.ht == a.rh * 16)
tap('mode'); tap('Blank page'); tap('Picture'); ok('Picture of the squared page', len(os.listdir(ALB)) == 4 and a.page == 1); tap('Blank page')
bx = a.bar.x; post(a.bar.h, 0x201, 1, 20, 20); post(a.bar.h, 0x200, 1, -180, 20); post(a.bar.h, 0x202, 0, 20, 20); ok('the bar can be dragged', a.bar.x == bx - 200)
tap('Screen'); ok('Screen moves it to the next screen (%d of %d)' % (a.no + 1, len(P.screens())), (a.sheet.x, a.sheet.y) == P.screens()[a.no][:2]); u.SendMessageW(a.sheet.h, 0x7E, 0, 0); pump(); ok('it survives a change of screens', N() == 2)
ex = u.GetWindowLongPtrW(a.sheet.h, -20); ok('it never takes the keyboard', ex & 0x08000000 and u.SendMessageW(a.sheet.h, 0x21, 0, 0) == 3)
a.to(0); t = time.perf_counter(); pline('pen', 50, 50, WW - 200, HH - 50, n=300); t = (time.perf_counter() - t) / 300 * 1000; ok('one step of the pen takes %.1f ms' % t, t < 8)
tap('Clear'); ok('Clear', N() == 0)
tap('Blank page'); R_ = np.random.default_rng(1)
for i in range(500): p = np.cumsum(R_.normal(0, 6, (40, 2)), 0) + R_.random(2) * [WW * 3, HH * 3]; p = [(float(x), float(y), .5) for x, y in p]; a.ink[1].append({'c': i % 5, 'w': 5, 'p': p, 'b': (min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p))})
def ms(f, n=10): t = time.perf_counter(); [f() for _ in range(n)]; return (time.perf_counter() - t) / n * 1000
t = ms(lambda: a.shift(-9, -7)); ok('moving a page with 20000 points takes %.0f ms a step' % t, t < 33); t = ms(a.draw, 3); ok('drawing it new %.0f ms' % t, t < 150); a.z = .35; t = ms(a.draw, 3); ok('all of it at once %.0f ms' % t, t < 400); a.z = 1; t = time.perf_counter(); b = P.page_pdf.pdf(a.ink[1], P.COL); ok('its PDF takes %.1f s and %d KB' % (time.perf_counter() - t, len(b) // 1024), time.perf_counter() - t < 2)
a.dirty = True; k = len(os.listdir(TMP)); tap('Close'); ok('Close saves a page that is not saved yet', len(os.listdir(TMP)) == k + 1 and not quit_); e = time.time() + 4
while time.time() < e and not quit_: pump(); time.sleep(.05)
ok('Close', bool(quit_)); print('wrong:', bad); sys.exit(bool(bad))
