"""Screen pen: write over any program (Octave, RoboDK, PowerPoint) with the S Pen of the tab, a finger or the mouse.
python screen_pen.py [screen number]      without a number: the last screen that is not the main one, also when that screen is switched on later
python screen_pen.py --start              as Windows starts it when a teacher signs in: a small bar, and Use, so nothing is in the way
Write = the pen writes and the programs below get no clicks.   Use = the ink stays and the programs work as usual.
Page = a squared page that starts in the top left corner and has no end to the right and down: the pen writes, a finger moves the page (mouse: wheel or right button), - and + zoom, Save PDF writes it to Documents\\Whiteboard.
Picture = the screen as it is now, with the ink and without the bar, as a PNG in the Pictures folder.
A tap on the dots folds the bar to three buttons.
One transparent window lies over the screen; a small bar at the right edge has the buttons (drag it at the dots)."""
import ctypes as C, os, sys, time
from ctypes import wintypes as W
def tell(t, ms=0): C.windll.user32.MessageBoxTimeoutW(None, t, 'Screen pen', 0x50040, 0, ms)   # started from the icon there is no console, so a fault would stay unseen
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, 'lib'))   # a copy of OpenCV: Windows' own Python has none
try:
    import numpy as np, cv2, page_pdf
    from page_pdf import SQ, GRID
    from PIL import Image, ImageDraw, ImageFont, ImageGrab
except ImportError as e:
    if sys.stderr is None: tell('The screen pen cannot start: %s' % e)
    raise
u = C.WinDLL('user32', use_last_error=True); g = C.WinDLL('gdi32'); k = C.WinDLL('kernel32', use_last_error=True)
LR = C.c_ssize_t; PROC = C.WINFUNCTYPE(LR, W.HWND, W.UINT, W.WPARAM, W.LPARAM)
class WC(C.Structure): _fields_ = [('style', W.UINT), ('proc', PROC), ('a', C.c_int), ('b', C.c_int), ('inst', W.HANDLE), ('icon', W.HANDLE), ('cursor', W.HANDLE), ('brush', W.HANDLE), ('menu', W.LPCWSTR), ('name', W.LPCWSTR)]
class BH(C.Structure): _fields_ = [('s', W.DWORD), ('w', W.LONG), ('h', W.LONG), ('p', W.WORD), ('bc', W.WORD), ('c', W.DWORD), ('i', W.DWORD), ('x', W.LONG), ('y', W.LONG), ('u', W.DWORD), ('im', W.DWORD)]
class ULW(C.Structure): _fields_ = [('size', W.DWORD), ('dst', W.HDC), ('pdst', C.POINTER(W.POINT)), ('psize', C.POINTER(W.SIZE)), ('src', W.HDC), ('psrc', C.POINTER(W.POINT)), ('key', W.DWORD), ('blend', C.POINTER(W.DWORD)), ('flags', W.DWORD), ('dirty', C.POINTER(W.RECT))]
class PINFO(C.Structure): _fields_ = [('type', W.DWORD), ('id', C.c_uint32), ('frame', C.c_uint32), ('flags', C.c_uint32), ('dev', W.HANDLE), ('hwnd', W.HWND), ('px', W.POINT), ('hi', W.POINT), ('pxr', W.POINT), ('hir', W.POINT), ('time', W.DWORD), ('hist', C.c_uint32), ('data', C.c_int32), ('keys', W.DWORD), ('perf', C.c_uint64), ('change', C.c_int)]
class PEN(C.Structure): _fields_ = [('p', PINFO), ('penflags', C.c_uint32), ('mask', C.c_uint32), ('pressure', C.c_uint32), ('rot', C.c_uint32), ('tx', C.c_int32), ('ty', C.c_int32)]
def sig(f, r, *a): f.restype = r; f.argtypes = a
sig(u.DefWindowProcW, LR, W.HWND, W.UINT, W.WPARAM, W.LPARAM); sig(u.CreateWindowExW, W.HWND, W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD, C.c_int, C.c_int, C.c_int, C.c_int, W.HWND, W.HANDLE, W.HANDLE, C.c_void_p); sig(u.UpdateLayeredWindowIndirect, W.BOOL, W.HWND, C.POINTER(ULW)); sig(u.GetWindowLongPtrW, LR, W.HWND, C.c_int); sig(u.SetWindowLongPtrW, LR, W.HWND, C.c_int, LR); sig(u.SetWindowPos, W.BOOL, W.HWND, W.HWND, C.c_int, C.c_int, C.c_int, C.c_int, W.UINT)
sig(u.LoadCursorW, W.HANDLE, W.HANDLE, C.c_void_p); sig(u.SetCapture, W.HWND, W.HWND); sig(u.ShowWindow, W.BOOL, W.HWND, C.c_int); sig(u.GetPointerType, W.BOOL, C.c_uint32, C.POINTER(W.DWORD)); sig(u.GetPointerInfo, W.BOOL, C.c_uint32, C.POINTER(PINFO)); sig(u.GetPointerPenInfo, W.BOOL, C.c_uint32, C.POINTER(PEN)); sig(u.ClientToScreen, W.BOOL, W.HWND, C.POINTER(W.POINT)); sig(k.GetModuleHandleW, W.HANDLE, W.LPCWSTR); sig(u.SetTimer, C.c_size_t, W.HWND, C.c_size_t, W.UINT, C.c_void_p); sig(u.KillTimer, W.BOOL, W.HWND, C.c_size_t); sig(k.CreateMutexW, W.HANDLE, C.c_void_p, W.BOOL, W.LPCWSTR)
sig(g.CreateCompatibleDC, W.HDC, W.HDC); sig(g.CreateDIBSection, W.HBITMAP, W.HDC, C.c_void_p, W.UINT, C.POINTER(C.c_void_p), W.HANDLE, W.DWORD); sig(g.SelectObject, W.HANDLE, W.HDC, W.HANDLE); sig(g.DeleteObject, W.BOOL, W.HANDLE); sig(g.DeleteDC, W.BOOL, W.HDC)
sig(u.FindWindowW, W.HWND, W.LPCWSTR, W.LPCWSTR); sig(u.PostMessageW, W.BOOL, W.HWND, W.UINT, W.WPARAM, W.LPARAM); WAKE = u.RegisterWindowMessageW('KDScreenPen open')
MON = C.WINFUNCTYPE(W.BOOL, W.HANDLE, W.HDC, C.POINTER(W.RECT), W.LPARAM); sig(u.EnumDisplayMonitors, W.BOOL, W.HDC, C.c_void_p, MON, W.LPARAM)
def screens():
    L = []; f = MON(lambda h, d, r, _: L.append((r[0].left, r[0].top, r[0].right - r[0].left, r[0].bottom - r[0].top)) or True); u.EnumDisplayMonitors(None, None, f, 0); return sorted(L, key=lambda r: (r[:2] != (0, 0), r[0], r[1]))   # the main screen starts at 0, 0
def pointer(i):
    """what the touching pointer is: (kind, x, y on the whole desktop, pressure 0..1 or None, eraser)"""
    t = W.DWORD(); u.GetPointerType(i, C.byref(t))
    if t.value == 3:
        q = PEN(); u.GetPointerPenInfo(i, C.byref(q)); return 'pen', q.p.px.x, q.p.px.y, (q.pressure / 1024 if q.mask & 1 else None), bool(q.penflags & 7)   # side button, turned pen or eraser end
    q = PINFO(); u.GetPointerInfo(i, C.byref(q)); return ('touch' if t.value == 2 else 'mouse'), q.px.x, q.px.y, None, False
class Layer:
    """a window whose picture, with its own transparency, is the array a (blue, green, red, alpha)"""
    def __init__(s, title, x, y, w, h): s.h = u.CreateWindowExW(0x08080088, 'KDScreenPen', title, 0x80000000, x, y, w, h, None, None, k.GetModuleHandleW(None), None); assert s.h, C.get_last_error(); s.dc = None; s.place(x, y, w, h)   # layered, on top, no taskbar button, never takes the keyboard
    def place(s, x, y, w, h):
        if s.dc: g.DeleteDC(s.dc); g.DeleteObject(s.bmp)
        s.x, s.y, s.w, s.ht = x, y, w, h; p = C.c_void_p(); b = BH(40, w, -h, 1, 32, 0, 0, 0, 0, 0, 0); s.dc = g.CreateCompatibleDC(None); s.bmp = g.CreateDIBSection(s.dc, C.byref(b), 0, C.byref(p), None, 0); g.SelectObject(s.dc, s.bmp); s.a = np.ctypeslib.as_array(C.cast(p, C.POINTER(C.c_uint8)), (h, w, 4))
    def push(s, box=None):
        z = ULW(C.sizeof(ULW), None, C.pointer(W.POINT(s.x, s.y)), C.pointer(W.SIZE(s.w, s.ht)), s.dc, C.pointer(W.POINT(0, 0)), 0, C.pointer(W.DWORD(0x01FF0000)), 2, C.pointer(W.RECT(*box)) if box else None); return u.UpdateLayeredWindowIndirect(s.h, C.byref(z))
COL = [(29, 35, 48), (211, 47, 47), (31, 138, 63), (36, 83, 201), (224, 123, 0)]   # the colours of the board slides
WID = [2, 5, 9, 16]; ZOOM = [.1, .15, .25, .35, .5, .7, 1, 1.4, 2, 3, 4]
TOP = [('grip',), ('mode',), (0,), (1,), (2,), (3,), (4,), ('w0', 'w1'), ('w2', 'w3'), ('Eraser',), ('Undo',), ('Clear',), ('Blank page',), ('Picture',)]; PAGE = [('-', '+'), ('See all',), ('Save PDF',)]; END = [('Screen',), ('Close',)]
SMALL = [('grip',), ('mode',), ('Picture',)]
def pictures(): return page_pdf.known('33E28130-4E1E-4676-835A-98395C3BC3BB', 'Pictures')
def grab(x, y, w, h):
    """what this part of the desktop shows now, the ink of the pen too"""
    for _ in range(3): C.windll.dwmapi.DwmFlush()   # until Windows has drawn the screen without the bar
    return ImageGrab.grab((x, y, x + w, y + h), include_layered_windows=True, all_screens=True)
class App:
    clock = staticmethod(time.monotonic); folder = None; album = None; small = False; grab = staticmethod(grab)
    def __init__(s, no=None, quiet=False):
        s.wc = WC(0, PROC(s.proc), 0, 0, k.GetModuleHandleW(None), None, u.LoadCursorW(None, 32515), None, None, 'KDScreenPen'); assert u.RegisterClassW(C.byref(s.wc)), C.get_last_error()
        L = screens(); s.no = min(no if no is not None else len(L) - 1, len(L) - 1); s.auto = no is None; s.write = not quiet; s.small = quiet; s.page = 0; s.ink = {0: [], 1: []}; s.past = {0: [], 1: []}; s.col = 1; s.wid = 1; s.rub = False; s.cur = None; s.pen = False; s.drag = None; s.sheet = s.bar = s.note = None
        s.ox = s.oy = 0.; s.z = 1.; s.back = s.gone = None; s.pan = None; s.pen_at = -9.; s.dirty = False; s.leaving = False   # the view of the page: what its top left corner shows, and the zoom
        x, y, w, h = L[s.no]; s.sheet = Layer('Screen pen: ink', x, y, w, h); s.scale(); s.bar = Layer('Screen pen: bar', x + w - s.bw - s.m, s.home(y, h), s.bw, s.bh); s.note = Layer('Screen pen: message', x, y, 10, 10); u.SetWindowLongPtrW(s.note.h, -20, u.GetWindowLongPtrW(s.note.h, -20) | 0x20); s.mode(s.write); s.buttons(); u.ShowWindow(s.sheet.h, 4); u.ShowWindow(s.bar.h, 4); s.top()
    rows = property(lambda s: SMALL if s.small else TOP + (PAGE if s.page else []) + END)
    bh = property(lambda s: s.rh * len(s.rows))
    Z = property(lambda s: s.z * s.f)   # points of the screen for one unit of the page
    def scale(s): s.f = max(.78, s.sheet.ht / 1080); s.bw = int(96 * s.f); s.rh = int(48 * s.f); s.m = int(10 * s.f)
    def home(s, y, h): return y + (h - (s.rh * len(TOP + END) if s.small else s.bh)) // 2   # the small bar lies where the dots of the open one are, so it opens under the pen
    def top(s): [u.SetWindowPos(l.h, W.HWND(-1), 0, 0, 0, 0, 0x13) for l in (s.sheet, s.bar, s.note)]
    # the page: strokes in its own units, so the view can go anywhere
    def paint(s, x0, y0, x1, y1):
        """draws this part of the screen new: paper, squares, ink"""
        v = s.sheet.a[y0:y1, x0:x1]; v[:] = 255; Z = s.Z; q = SQ
        while q * Z < 18: q *= 2
        for o, a, b, col in ((s.ox, x0, x1, True), (s.oy, y0, y1, False)):
            for n in range(int((o + a / Z) // q), int((o + b / Z) // q) + 2):
                t = round((n * q - o) * Z) - a
                if 0 <= t < b - a: v[(slice(None), t) if col else t] = (*GRID[::-1], 255)
        L, T, R, B = s.ox + x0 / Z, s.oy + y0 / Z, s.ox + x1 / Z, s.oy + y1 / Z
        for st in s.ink[1]:
            b, w = st['b'], st['w'] + 2 / Z
            if b[0] - w < R and b[2] + w > L and b[1] - w < B and b[3] + w > T: s.line(v, st, 0, x0, y0)
    def line(s, v, st, i, x0=0, y0=0):
        """the stroke from its point i on, on the picture v that starts at x0, y0"""
        Z = s.Z; f = Z * 16; X, Y = s.ox + x0 / Z, s.oy + y0 / Z; P = st['p']; a = P[max(0, i - 1)]; a = (round((a[0] - X) * f), round((a[1] - Y) * f)); c = (*COL[st['c']][::-1], 255); w = st['w'] * Z
        for x, y, p in P[i:]: b = (round((x - X) * f), round((y - Y) * f)); cv2.line(v, a, b, c, max(1, round(w * (.5 + p))), cv2.LINE_AA, 4); a = b
    def shift(s, dx, dy):
        """moves the page by whole points: the picture is pushed along and only the new edges are drawn. It stops at the top left corner, 0, 0"""
        a, w, h = s.sheet.a, s.sheet.w, s.sheet.ht; X, Y = s.ox - dx / s.Z, s.oy - dy / s.Z; X, Y = X if X > 1e-6 else 0., Y if Y > 1e-6 else 0.; dx, dy = (s.ox - X) * s.Z, (s.oy - Y) * s.Z; s.ox, s.oy = X, Y
        if abs(dx - round(dx)) + abs(dy - round(dy)) > 1e-3: return s.draw()   # the last bit up to the corner is not a whole point
        dx, dy = round(dx), round(dy)
        if not dx and not dy: return
        if abs(dx) >= w or abs(dy) >= h: return s.draw()
        a[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)].copy()
        if dx: s.paint(*((0, 0, dx, h) if dx > 0 else (w + dx, 0, w, h)))
        if dy: s.paint(*((0, 0, w, dy) if dy > 0 else (0, h + dy, w, h)))
        s.sheet.push()
    def zoom(s, d, x=None, y=None):
        x, y = (s.sheet.w / 2 if s.ox else 0, s.sheet.ht / 2 if s.oy else 0) if x is None else (x, y); n = [v for v in ZOOM if (v > s.z * 1.01 if d > 0 else v < s.z * .99)]
        if n: X, Y = s.ox + x / s.Z, s.oy + y / s.Z; s.z = n[0 if d > 0 else -1]; s.ox, s.oy = max(0., X - x / s.Z), max(0., Y - y / s.Z); s.back = None; s.draw()
    def all(s):
        if s.back: s.ox, s.oy, s.z = s.back; s.back = None; return s.draw()
        if not s.ink[1]: return
        s.back = (s.ox, s.oy, s.z); x0, y0, w, h = page_pdf.area(s.ink[1]); W_ = s.sheet.w - s.bw - 2 * s.m; s.z = min(1, W_ / w / s.f, s.sheet.ht / h / s.f); s.ox, s.oy = float(x0), float(y0); s.draw()
    def save(s):
        try: p = page_pdf.save(s.ink[1], COL, s.folder)
        except Exception as e: s.say('Could not save the page: %s' % (getattr(e, 'strerror', None) or e)); return False
        s.dirty = False; s.say('Saved as PDF: ' + os.path.join(*p.replace('/', os.sep).split(os.sep)[-3:])); return True
    def shot(s):
        """the screen as a picture: the bar and the message step aside for a moment"""
        try:
            [u.ShowWindow(l.h, 0) for l in (s.bar, s.note)]
            try: im = s.grab(s.sheet.x, s.sheet.y, s.sheet.w, s.sheet.ht)
            finally: u.ShowWindow(s.bar.h, 4); s.top()
            d = s.album or pictures(); os.makedirs(d, exist_ok=True); t = time.strftime('Whiteboard %Y-%m-%d %H.%M.%S'); n = 1; p = os.path.join(d, t + '.png')
            while os.path.exists(p): n += 1; p = os.path.join(d, '%s (%d).png' % (t, n))   # never over an older one
            with open(p, 'xb') as f: im.convert('RGB').save(f, 'PNG')
            s.say('Saved in Pictures: ' + os.path.basename(p)); return p
        except Exception as e: s.say('Could not save the picture: %s' % (getattr(e, 'strerror', None) or e))
    def say(s, t, ms=5000):
        fo = ImageFont.truetype('arialbd.ttf', int(22 * s.f)); w = min(int(fo.getlength(t) + 48 * s.f), s.sheet.w); h = int(56 * s.f); im = Image.new('RGBA', (w, h), (29, 35, 48, 255)); ImageDraw.Draw(im).text((w / 2, h / 2), t, font=fo, fill=(255, 255, 255, 255), anchor='mm'); n = s.note
        n.place(s.sheet.x + (s.sheet.w - w) // 2, s.sheet.y + s.sheet.ht - 2 * h, w, h); n.a[:] = np.asarray(im)[..., [2, 1, 0, 3]]; n.push(); u.ShowWindow(n.h, 4); s.top(); u.SetTimer(n.h, 1, ms, None)
    # ink over the program
    def seg(s, st, i):
        p = st['p']; a, b = p[max(0, i - 1)], p[i]; w = max(1, int(round(st['w'] * s.f * (.5 + b[2])))); r = w + 3; x0, y0 = max(0, min(a[0], b[0]) - r), max(0, min(a[1], b[1]) - r); x1, y1 = min(s.sheet.w, max(a[0], b[0]) + r), min(s.sheet.ht, max(a[1], b[1]) + r)
        if x1 <= x0 or y1 <= y0: return None
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.line(m, (a[0] - x0, a[1] - y0), (b[0] - x0, b[1] - y0), 255, w, cv2.LINE_AA); m = m[..., None].astype(np.uint16); c = np.array([*COL[st['c']][::-1], 255], np.uint16); q = s.sheet.a[y0:y1, x0:x1]; q[:] = (c * m + q * (255 - m)) // 255; return x0, y0, x1, y1
    def draw(s):
        if s.page: s.paint(0, 0, s.sheet.w, s.sheet.ht); return s.sheet.push()
        s.sheet.a[:] = (0, 0, 0, 1 if s.write else 0)   # one part in 255 is invisible, but it catches the pen
        for st in s.ink[0]: [s.seg(st, i) for i in range(len(st['p']))]
        s.sheet.push()
    def wipe(s, x, y):
        def near(st):
            p = np.array([q[:2] for q in st['p']], float); a, d = (p[:-1], p[1:] - p[:-1]) if len(p) > 1 else (p, p * 0); l = (d ** 2).sum(1); t = np.clip(((np.array([x, y]) - a) * d).sum(1) / np.where(l > 0, l, 1), 0, 1); return np.hypot(*(a + t[:, None] * d - [x, y]).T).min() < (16 / s.z if s.page else 16 * s.f)
        L = [q for q in s.ink[s.page] if not near(q)]
        if len(L) != len(s.ink[s.page]):
            if not s.cur['n']: s.keep(); s.cur['n'] = 1   # one Undo brings back all that one stroke of the eraser took
            s.ink[s.page] = L; s.draw()
    def keep(s): s.past[s.page] = s.past[s.page][-199:] + [s.ink[s.page][:]]; s.dirty = s.dirty or bool(s.page); s.leaving = False
    def down(s, i, kind, x, y, p, er):
        if kind == 'pen': s.pen = True
        if s.cur or not s.write or (kind == 'touch' and s.pen): return   # a palm, once the pen was seen
        s.cur = {'i': i, 'rub': er or s.rub, 'n': 0, 's': {'c': s.col, 'w': WID[s.wid], 'p': []}}
        if not s.cur['rub']: s.keep(); s.ink[s.page].append(s.cur['s'])
        s.move(i, x, y, p)
    def move(s, i, x, y, p):
        if not s.cur or s.cur['i'] != i: return
        if s.page: x, y = s.ox + x / s.Z, s.oy + y / s.Z
        if s.cur['rub']: return s.wipe(x, y)
        if s.page:
            st = s.cur['s']; st['p'].append((x, y, .5 if p is None else p)); b = st.get('b', (x, y, x, y)); st['b'] = (min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)); n = len(st['p']) - 1; s.line(s.sheet.a, st, n); a = st['p'][max(0, n - 1)]; r = st['w'] * 1.5 * s.Z + 3
            q = [int((min(a[0], x) - s.ox) * s.Z - r), int((min(a[1], y) - s.oy) * s.Z - r), int((max(a[0], x) - s.ox) * s.Z + r), int((max(a[1], y) - s.oy) * s.Z + r)]; q = max(0, q[0]), max(0, q[1]), min(s.sheet.w, q[2]), min(s.sheet.ht, q[3]); return s.sheet.push(q) if q[2] > q[0] and q[3] > q[1] else None
        s.cur['s']['p'].append((x, y, .5 if p is None else p)); b = s.seg(s.cur['s'], len(s.cur['s']['p']) - 1); (s.sheet.push(b) if b else 0)
    def up(s, i): s.cur = None if s.cur and s.cur['i'] == i else s.cur
    # the bar
    def buttons(s):
        if s.bar.ht != s.bh: s.bar.place(s.bar.x, max(s.sheet.y, min(s.bar.y, s.sheet.y + s.sheet.ht - s.bh)), s.bw, s.bh)
        im = Image.new('RGBA', (s.bw, s.bh), (242, 240, 234, 255)); d = ImageDraw.Draw(im); fo = ImageFont.truetype('arialbd.ttf', int(16 * s.f)); blue = (47, 84, 150, 255); dark = (29, 35, 48, 255)
        for j, row in enumerate(s.rows):
            for m, b in enumerate(row):
                y = j * s.rh; cw = s.bw / len(row); box = (m * cw + 4, y + 3, (m + 1) * cw - 5, y + s.rh - 4); mid = ((m + .5) * cw, y + s.rh / 2); sel = (b == 'mode' and s.write) or (b == 'Eraser' and s.rub) or (b == 'Blank page' and s.page) or (b == 'See all' and s.back is not None)
                if b == 'grip': [d.ellipse((mid[0] + o - 3, mid[1] - 3, mid[0] + o + 3, mid[1] + 3), fill=(120, 125, 140, 255)) for o in (-14, 0, 14)]; continue
                if isinstance(b, int): r = s.rh * .33; c = (mid[0] - r, mid[1] - r, mid[0] + r, mid[1] + r); (d.ellipse((c[0] - 5, c[1] - 5, c[2] + 5, c[3] + 5), outline=blue, width=3) if b == s.col and not s.rub else 0); d.ellipse(c, fill=COL[b] + (255,)); continue
                if b[0] == 'w' and len(b) == 2: t = WID[int(b[1])] * s.f; on = int(b[1]) == s.wid; d.rounded_rectangle(box, 8, fill=(255, 255, 255, 255), outline=blue if on else (200, 207, 220, 255), width=3 if on else 1); d.rounded_rectangle((mid[0] - cw * .25, mid[1] - t / 2, mid[0] + cw * .25, mid[1] + t / 2), t / 2, fill=dark); continue
                d.rounded_rectangle(box, 8, fill=blue if sel else (255, 255, 255, 255), outline=(200, 207, 220, 255)); t = {'mode': 'Write' if s.write else 'Use', 'Blank page': 'Page', '-': '\u2212'}.get(b, b); d.text(mid, t, font=fo, fill=(255, 255, 255, 255) if sel else dark, anchor='mm')
        s.bar.a[:] = np.asarray(im)[..., [2, 1, 0, 3]]; s.bar.push()
    def mode(s, w): s.write = w; e = u.GetWindowLongPtrW(s.sheet.h, -20); u.SetWindowLongPtrW(s.sheet.h, -20, (e & ~0x20) if w or s.page else (e | 0x20)); s.draw()   # Use: every click goes through to the program below
    def press(s, b):
        if isinstance(b, int): s.col = b; s.rub = False; (s.mode(True) if not s.write else 0)
        elif b[0] == 'w' and len(b) == 2: s.wid = int(b[1]); s.rub = False; (s.mode(True) if not s.write else 0)
        elif b == 'mode': s.page = 0; s.mode(not s.write)
        elif b == 'Eraser': s.rub = not s.rub; (s.mode(True) if not s.write else 0)
        elif b == 'Undo':
            if s.past[s.page]:
                s.ink[s.page] = q = s.past[s.page].pop(); (s.see(*s.gone[1]) if s.page and s.gone and q is s.gone[0] else 0); s.dirty = s.dirty or bool(s.page); s.draw()
        elif b == 'Clear': (s.keep() if s.ink[s.page] else 0); s.gone = (s.past[1][-1], (s.ox, s.oy, s.z)) if s.page and s.ink[1] else s.gone; s.ink[s.page] = []; (s.see() if s.page else 0); s.draw()   # an empty page starts in the corner again; Undo brings ink and place back
        elif b == 'Blank page': s.page = 1 - s.page; (s.see() if s.page and not s.ink[1] else 0); s.mode(True)
        elif b == 'Picture': return s.shot()
        elif b == 'Screen': s.auto = False; s.to(s.no + 1)
        elif b in ('-', '+'): s.zoom(1 if b == '+' else -1)
        elif b == 'See all': s.all()
        elif b == 'Save PDF': s.save() if s.ink[1] else s.say('The page is empty.')
        elif b == 'Close': return s.leave()
        s.buttons(); s.top()
    def leave(s):
        """a page that is not saved yet is saved first; if that fails, only a second Close closes"""
        if s.dirty and s.ink[1] and not s.leaving:
            s.leaving = True
            if s.save(): u.SetTimer(s.note.h, 2, 2000, None)
            else: s.say('Could not save the page. Press Close again to close without it.', 8000)
        else: u.PostQuitMessage(0)
    def to(s, no):
        L = screens(); s.no = no % len(L); x, y, w, h = L[s.no]; s.cur = s.pan = None
        if (w, h) != (s.sheet.w, s.sheet.ht): fx, fy = w / s.sheet.w, h / s.sheet.ht; [st.update(p=[(int(a * fx), int(b * fy), c) for a, b, c in st['p']]) for st in {id(q): q for l in s.past[0] + [s.ink[0]] for q in l}.values()]
        s.sheet.place(x, y, w, h); s.scale(); s.bar.place(x + w - s.bw - s.m, s.home(y, h), s.bw, s.bh); s.draw(); s.buttons()
    def wake(s): s.small = False; s.mode(True); s.to(s.no); s.top()   # the icon was opened while the pen runs: the bar opens at its place
    # Windows' messages: pens and fingers come as pointers, the mouse as mouse
    def proc(s, h, m, w, l):
        try:
            if m in (0x245, 0x246, 0x247, 0x24C):
                i = w & 0xFFFF
                if m == 0x24C: s.drag = None; s.up(i); s.pan = None if s.pan and s.pan['i'] == i else s.pan; return 0
                kind, x, y, p, er = pointer(i); return s.event({0x246: 'down', 0x245: 'move', 0x247: 'up'}[m], h, i, kind, x, y, p, er, bool((w >> 16) & 4))
            if m in (0x204, 0x205) or (m == 0x200 and w & 2):   # the right button moves the page
                q = W.POINT(C.c_short(l & 0xFFFF).value, C.c_short((l >> 16) & 0xFFFF).value); u.ClientToScreen(h, C.byref(q)); (u.SetCapture(h) if m == 0x204 else u.ReleaseCapture() if m == 0x205 else 0); s.hand({0x204: 'down', 0x200: 'move', 0x205: 'up'}[m], -1, q.x, q.y); return 0
            if m in (0x200, 0x201, 0x202):
                q = W.POINT(C.c_short(l & 0xFFFF).value, C.c_short((l >> 16) & 0xFFFF).value); u.ClientToScreen(h, C.byref(q)); (u.SetCapture(h) if m == 0x201 else u.ReleaseCapture() if m == 0x202 else 0); return s.event({0x201: 'down', 0x200: 'move', 0x202: 'up'}[m], h, 0, 'mouse', q.x, q.y, None, False, bool(w & 1))
            if m in (0x20A, 0x20E) and s.page and s.sheet:   # wheel: up and down; with Shift or a tilting wheel sideways; with Ctrl zoom
                d = C.c_short((w >> 16) & 0xFFFF).value; x, y = C.c_short(l & 0xFFFF).value - s.sheet.x, C.c_short((l >> 16) & 0xFFFF).value - s.sheet.y
                if m == 0x20A and w & 8: s.zoom(d, x, y); s.buttons()
                elif d: a = round(d / 120 * 90 * s.f); s.back = None; s.shift(*((-a, 0) if m == 0x20E else (a, 0) if w & 4 else (0, a)))
                return 0
            if m == 0x113:
                u.KillTimer(h, w); (u.PostQuitMessage(0) if w == 2 else u.ShowWindow(h, 0)); return 0
            if m == WAKE and s.bar and h == s.bar.h: s.wake(); return 0
            if m == 0x16 and w: (s.save() if s.dirty and s.ink[1] else 0); u.PostQuitMessage(0); return 0   # Windows shuts down, or the installer needs the files
            if m == 0x21: return 3   # no window takes the keyboard from Octave
            if m == 0x7E and s.bar: s.to(len(screens()) - 1 if s.auto else s.no); return 0   # a screen came or went
            if m == 0x10: s.leave(); return 0
        except Exception: import traceback; traceback.print_exc()
        return u.DefWindowProcW(h, m, w, l)
    def event(s, what, h, i, kind, x, y, p, er, touching):
        if s.bar and h == s.bar.h:
            r = s.rows; r = r[max(0, min(len(r) - 1, (y - s.bar.y) // s.rh))]; b = r[max(0, min(len(r) - 1, int((x - s.bar.x) * len(r) / s.bw)))]
            if what == 'down': s.drag = (x - s.bar.x, y - s.bar.y) if b == 'grip' else b; s.at = (x, y); s.far = False
            elif what == 'move' and isinstance(s.drag, tuple) and touching:
                if not s.far and abs(x - s.at[0]) + abs(y - s.at[1]) <= 8 * s.f: return 0   # a tap, not a pull
                s.far = True; S = s.sheet; s.bar.x = max(S.x, min(S.x + S.w - s.bw, x - s.drag[0])); s.bar.y = max(S.y, min(S.y + S.ht - s.bh, y - s.drag[1])); s.bar.push()
            elif what == 'up':
                a, s.drag = s.drag, None
                if isinstance(a, tuple) and b == 'grip' and not s.far: s.small = not s.small; s.buttons(); s.top()   # a tap on the dots folds the bar
                (s.press(b) if a == b and s.bar.x <= x < s.bar.x + s.bw and b != 'grip' else 0)
            return 0
        if kind == 'pen':
            s.pen_at = s.clock()
            if s.pan: (s.view(s.pan['o']) if s.pen_at - s.pan['t'] < 1 else 0); s.pan = None   # that was the palm, just before the pen: put the page back
        if kind == 'touch' and s.page: s.hand(what, i, x, y); return 0
        X, Y = x - s.sheet.x, y - s.sheet.y
        if what == 'down': s.down(i, kind, X, Y, p, er)
        elif what == 'move' and touching: s.move(i, X, Y, p)
        elif what == 'up': s.up(i)
        return 0
    def view(s, o): s.ox, s.oy = o; s.draw()
    def see(s, x=0., y=0., z=1.): s.ox, s.oy, s.z = x, y, z; s.back = None
    def hand(s, what, i, x, y):
        """a finger or the right mouse button moves the page; not while the pen writes or is near, and 0.6 s after"""
        if what == 'down': s.pan = {'i': i, 'x': x, 'y': y, 'o': (s.ox, s.oy), 't': s.clock(), 'on': False} if s.page and not s.pan and not s.cur and (i < 0 or s.clock() - s.pen_at > .6) else s.pan
        elif s.pan and s.pan['i'] == i:
            q = s.pan
            if what == 'up': s.pan = None; return s.draw() if q['on'] else None
            dx, dy = x - q['x'], y - q['y']
            if q['on'] or abs(dx) + abs(dy) > 8 * s.f:
                if s.back: s.back = None; s.buttons()
                q.update(x=x, y=y, on=True); (s.shift(dx, dy) if dx or dy else 0)
    def run(s):
        m = W.MSG()
        while u.GetMessageW(C.byref(m), None, 0, 0) > 0: u.TranslateMessage(C.byref(m)); u.DispatchMessageW(C.byref(m))
def check(d):
    """--check FOLDER : opens the pen for a second, writes one picture, one PDF and check.txt into FOLDER, and closes. For whoever installs it"""
    d = os.path.abspath(d); os.makedirs(d, exist_ok=True); r = 1
    try:
        a = App(); a.album = a.folder = d; a.ink[0] = [{'c': 1, 'w': 5, 'p': [(200 + 4 * i, 200, .5) for i in range(100)]}]; a.mode(False); a.buttons(); time.sleep(.3); q = a.shot(); assert q, 'no picture'; n = Image.open(q).convert('RGB').getpixel((400, 200)); assert n == COL[1], 'the ink is not in the picture: %s' % (n,)
        a.press('Blank page'); a.ink[1] = [{'c': 3, 'w': 5, 'p': [(80., 80., .5), (400., 240., .5)], 'b': (80, 80, 400, 240)}]; a.draw(); assert a.save(), 'no PDF'; t = 'OK, screen %d x %d' % (a.sheet.w, a.sheet.ht); r = 0
    except Exception as e: t = 'FAULT: %r' % e
    with open(os.path.join(d, 'check.txt'), 'w', encoding='utf-8') as f: f.write(t + '\n')
    return r
if __name__ == '__main__':
    try: u.SetProcessDpiAwarenessContext(C.c_void_p(-4))
    except Exception: u.SetProcessDPIAware()
    if sys.argv[1:2] == ['--check']: sys.exit(check(sys.argv[2]))
    lock = k.CreateMutexW(None, False, 'KDScreenPen')
    quiet = sys.argv[1:2] == ['--start']
    if C.get_last_error() == 183:   # it runs already: its bar opens
        h = u.FindWindowW('KDScreenPen', 'Screen pen: bar')
        if not quiet and not (h and u.PostMessageW(h, WAKE, 0, 0)): tell('The screen pen is already open. Its bar is at the right edge of one of your screens.', 8000)
        sys.exit()
    try: App(int(sys.argv[1]) - 1 if len(sys.argv) > 1 and not quiet else None, quiet).run()
    except Exception as e:
        if sys.stderr is None: tell('The screen pen stopped: %r' % e)
        raise
