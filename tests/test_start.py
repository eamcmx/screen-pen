"""python tests/test_start.py [PROGRAM.exe] : the start at sign-in (--start), on a hidden desktop. With PROGRAM.exe it also starts the built program, twice, as Windows and as a teacher would"""
import sys, os, time, ctypes as C
from ctypes import wintypes as W
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.dirname(H)]
import desk; D = desk.Desk('kd_pen_start'); import screen_pen as P
u = P.u; k = P.k; bad = 0; quit_ = []; u.WindowFromPoint.argtypes = [W.POINT]; u.WindowFromPoint.restype = W.HWND
def ok(t, v):
    global bad; bad += not v; print('ok   ' if v else 'WRONG', t, flush=True)
def pump():
    m = W.MSG()
    while u.PeekMessageW(C.byref(m), None, 0, 0, 1): (quit_.append(1) if m.message == 0x12 else u.DispatchMessageW(C.byref(m)))
real = P.screens(); print('screens', real); main = real[0]; other = (main[0] + 100, main[1] + 100, 1600, 900); now = [[main]]; P.screens = lambda: now[0]
a = P.App(None, True); under = u.CreateWindowExW(0, 'Static', 'PowerPoint', 0x90000100, main[0], main[1], main[2], main[3], None, None, None, None); a.top(); pump()
who = lambda x, y: {a.sheet.h: 'pen', a.bar.h: 'bar', under: 'PowerPoint'}.get(u.WindowFromPoint(W.POINT(x, y))); full = a.rh * 16
def tap(row): x, y = 20, row * a.rh + a.rh // 2; l = (y << 16) | x; [u.PostMessageW(a.bar.h, m, w, l) for m, w in ((0x201, 1), (0x202, 0))]; pump()
ok('it starts small and on Use', a.small and not a.write and a.bar.ht == 3 * a.rh); ok('every click reaches the program below', all(who(main[0] + x, main[1] + y) == 'PowerPoint' for x in (50, 700, main[2] // 2) for y in (50, 500, main[3] - 50))); ok('only the bar itself takes one', who(a.bar.x + 20, a.bar.y + 60) == 'bar')
y0 = a.bar.y; tap(0); ok('a tap on the dots opens it at the same place, all of it on the screen', not a.small and a.bar.y == y0 and a.bar.ht == full and y0 + full <= main[1] + main[3]); ok('and it is in the middle of the edge', abs(2 * (y0 - main[1]) + full - main[3]) <= 1)
tap(0); tap(1); ok('on the small bar, one tap on Use and the pen writes', a.write and a.small and who(main[0] + 700, main[1] + 500) == 'pen'); tap(1); ok('and one tap back', not a.write and who(main[0] + 700, main[1] + 500) == 'PowerPoint')
change = lambda L: (now.__setitem__(0, L), u.SendMessageW(a.sheet.h, 0x7E, 0, 0), pump())
change([main, other]); ok('the projector is switched on later: the bar goes there, still small and on Use', a.no == 1 and (a.sheet.x, a.sheet.w) == (other[0], 1600) and a.small and not a.write and other[0] <= a.bar.x < other[0] + 1600)
change([main]); ok('switched off: back to the main screen', a.no == 0 and a.sheet.w == main[2]); change([main, other]); ok('and on again', a.no == 1)
tap(0); tap(14); ok('Screen moves it to the main screen', a.no == 0); change([main, other]); ok('and there it stays when a screen changes', a.no == 0)
a.press('Blank page'); a.small = True; a.buttons(); u.PostMessageW(a.bar.h, P.WAKE, 0, 0); pump(); ok('the icon while it runs: the bar opens, on Write, and the page stays', not a.small and a.write and a.page == 1); a.press('mode')
u.SendMessageW(a.bar.h, 0x16, 1, 0); pump(); ok('it ends when Windows or the installer asks', bool(quit_)); [u.DestroyWindow(l.h) for l in (a.sheet, a.bar, a.note)]; u.DestroyWindow(under); pump()
if len(sys.argv) > 1:
    E = os.path.abspath(sys.argv[1]); bar = lambda: next((x for x in D.windows() if x[1] == 'Screen pen: bar'), None); q = []
    def start(*x): D.run(' '.join(['"%s"' % E, *x]), os.path.dirname(E)); q.append(D.pi); return D.pi
    def until(f, t=30):
        e = time.time() + t
        while time.time() < e:
            if f(): return True
            time.sleep(.1)
        return False
    done = lambda p, t=20: k.WaitForSingleObject(W.HANDLE(p.p), t * 1000) == 0
    try:
        t = time.time(); p = start('--start'); ok('the built program starts small (%.1f s)' % (time.time() - t) if until(bar) and bar()[3] < 200 else 'the built program does not start small', bool(bar()) and bar()[3] < 200); time.sleep(2)
        def used():   # processor seconds so far
            q = [C.c_uint64() for _ in range(4)]; k.GetProcessTimes(W.HANDLE(p.p), *[C.byref(x) for x in q]); return (q[2].value + q[3].value) / 1e7
        M = (C.c_size_t * 10)(); k.K32GetProcessMemoryInfo(W.HANDLE(p.p), M, C.sizeof(M)); c = used(); time.sleep(8); c = used() - c; print('      memory %.0f MB, processor %.2f s in 8 s of waiting' % (M[2] / 2**20, c)); ok('it rests while nobody uses it', M[2] > 0 and c < .1)
        b = start('--start'); ok('Windows starts it a second time: that one ends, nothing changes', done(b) and bar()[3] < 200); b = start(); ok('the icon: that one ends, the bar of the first opens', done(b) and until(lambda: bar() and bar()[3] > 600, 5)); ok('no message box', not any('OK' in x[1] or x[1] == 'Screen pen' for x in D.windows()))
        u.PostMessageW(bar()[0], 0x16, 1, 0); ok('it ends when the installer asks', done(p, 10))
    finally: [k.TerminateProcess(W.HANDLE(x.p), 1) for x in q if k.WaitForSingleObject(W.HANDLE(x.p), 0)]
print('wrong:', bad); sys.exit(bool(bad))
