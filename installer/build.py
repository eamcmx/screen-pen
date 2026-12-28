"""python installer/build.py : the pen as a program of its own (PyInstaller) and as an MSI for all users (WiX 3, the copy that Tauri keeps).
Result: installer/out/ScreenPen-VERSION-x64.msi. Working files go to installer/work. Raise VERSION and version.txt together: IT's computers take only a higher version."""
import glob, os, re, shutil, subprocess, sys, sysconfig
VERSION = '1.1.0'; MAKER = 'E. A. Merchan-Cruz'
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); WK = os.path.join(H, 'work'); OUT = os.path.join(H, 'out'); WIX = os.path.expandvars(r'%LOCALAPPDATA%\tauri\WixTools314'); APP = os.path.join(WK, 'dist', 'Screen Pen')
def run(*a):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True, cwd=WK, errors='replace'); (print(r.stdout[-2500:], r.stderr[-2500:]), sys.exit('failed: ' + os.path.basename(str(a[0])))) if r.returncode else None; return r
assert VERSION in open(os.path.join(H, 'version.txt')).read(); shutil.rmtree(WK, ignore_errors=True); os.makedirs(WK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
no = 'tkinter matplotlib scipy pandas fitz setuptools pkg_resources PyQt5 PyQt6 PySide6 IPython pytest yaml win32api win32con win32gui pywintypes pythoncom win32com cryptography lxml'.split()
run(sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean', '--windowed', '--onedir', '--name', 'Screen Pen', '--icon', os.path.join(P, 'pen.ico'), '--version-file', os.path.join(H, 'version.txt'), '--paths', P, '--distpath', 'dist', '--workpath', 'pyi', '--specpath', '.', *[x for m in no for x in ('--exclude-module', m)], os.path.join(P, 'screen_pen.py'))
[os.remove(f) for f in glob.glob(APP + '/_internal/cv2/*ffmpeg*')]   # video, never used
L = os.path.join(APP, 'licences'); os.makedirs(L); import cv2, numpy, PIL
SP = lambda m: os.path.dirname(os.path.dirname(m.__file__)); src = {'Python.txt': [os.path.join(sys.base_prefix, 'LICENSE.txt')], 'OpenCV.txt': glob.glob(os.path.dirname(cv2.__file__) + '/LICENSE*.txt'), 'NumPy.txt': glob.glob(SP(numpy) + '/numpy-*.dist-info/**/LICENSE*', recursive=True), 'Pillow.txt': glob.glob(SP(PIL) + '/pillow-*.dist-info/**/LICENSE*', recursive=True)}
for n, F in src.items():
    F = [f for f in F if os.path.isfile(f)]; assert F, 'no licence text for ' + n
    with open(os.path.join(L, n), 'w', encoding='utf-8') as o: o.write('\n\n'.join(open(f, encoding='utf-8', errors='replace').read() for f in F))
run(WIX + '/heat.exe', 'dir', APP, '-nologo', '-cg', 'Files', '-dr', 'INSTALLDIR', '-srd', '-sreg', '-scom', '-ag', '-var', 'var.App', '-out', 'files.wxs')
run(WIX + '/candle.exe', '-nologo', '-arch', 'x64', '-dApp=' + APP, '-dVersion=' + VERSION, '-dMaker=' + MAKER, '-dIcon=' + os.path.join(P, 'pen.ico'), '-out', WK + '/', os.path.join(H, 'screen_pen.wxs'), 'files.wxs')
msi = os.path.join(OUT, 'ScreenPen-%s-x64.msi' % VERSION); # ICE43 and ICE57 ask for one key per user; this package is for the whole computer, so its shortcuts and its key are the computer's
r = run(WIX + '/light.exe', '-nologo', '-spdb', '-sice:ICE43', '-sice:ICE57', '-out', msi, 'screen_pen.wixobj', 'files.wixobj'); print(r.stdout[-1500:])
n = sum(os.path.getsize(os.path.join(d, f)) for d, _, F in os.walk(APP) for f in F); print('program %.0f MB unpacked, installer %.1f MB: %s' % (n / 2**20, os.path.getsize(msi) / 2**20, msi)); subprocess.run([sys.executable, os.path.join(H, 'sheet.py'), VERSION, str(round(n / 2**20))], check=True)
