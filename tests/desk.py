# runs a program on its own hidden Windows desktop: nothing shows on the screen in use. Then lists, clicks and pictures its windows.
import ctypes as C,time
from ctypes import wintypes as W
from PIL import Image
u=C.WinDLL('user32',use_last_error=True); k=C.WinDLL('kernel32',use_last_error=True); g=C.WinDLL('gdi32')
u.CreateDesktopW.restype=W.HANDLE; u.CreateDesktopW.argtypes=[W.LPCWSTR,W.LPCWSTR,C.c_void_p,W.DWORD,W.DWORD,C.c_void_p]
class SI(C.Structure): _fields_=[('cb',W.DWORD),('r',W.LPWSTR),('desk',W.LPWSTR),('title',W.LPWSTR)]+[(x,W.DWORD) for x in 'x y xs ys xc yc fill flags'.split()]+[('show',W.WORD),('r2',W.WORD),('r3',C.c_void_p),('i',W.HANDLE),('o',W.HANDLE),('e',W.HANDLE)]
class PI(C.Structure): _fields_=[('p',W.HANDLE),('t',W.HANDLE),('pid',W.DWORD),('tid',W.DWORD)]
class Desk:
    def __init__(s,name='kdr_test'):
        s.name=name; s.h=u.CreateDesktopW(name,None,None,0,0x10000000,None); assert s.h,C.get_last_error(); u.SetThreadDesktop.argtypes=[W.HANDLE]; assert u.SetThreadDesktop(s.h),C.get_last_error()
        u.SetProcessDPIAware()
    def run(s,cmd,cwd):
        si=SI(); si.cb=C.sizeof(SI); si.desk=s.name; s.pi=PI(); ok=k.CreateProcessW(None,C.create_unicode_buffer(cmd),None,None,False,0x08000000,None,cwd,C.byref(si),C.byref(s.pi)); assert ok,C.get_last_error()
    def windows(s):
        L=[]; P=C.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM)
        def f(h,_):
            b=C.create_unicode_buffer(200); u.GetWindowTextW(h,b,200); r=W.RECT(); u.GetClientRect(h,C.byref(r))
            if u.IsWindowVisible(h): L.append((h,b.value,r.right,r.bottom))
            return True
        u.EnumDesktopWindows.argtypes=[W.HANDLE,P,W.LPARAM]; u.EnumDesktopWindows(s.h,P(f),0); return L
    def window(s,title,t=20):
        # the window, once its handle and size stay the same for a second
        e=time.time()+t; old=None; since=0
        while time.time()<e:
            x=next((x for x in s.windows() if title in x[1]),None)
            if not x or (old and x!=old) or not old: old,since=x,time.time()
            elif time.time()-since>1: return x
            time.sleep(.1)
        raise AssertionError('no window '+title)
    def pic(s,h,w,hh,out,flag=3):
        u.GetDC.restype=W.HDC; u.GetDC.argtypes=[W.HWND]; g.CreateCompatibleDC.restype=W.HDC; g.CreateCompatibleDC.argtypes=[W.HDC]; g.CreateCompatibleBitmap.restype=W.HBITMAP; g.CreateCompatibleBitmap.argtypes=[W.HDC,C.c_int,C.c_int]; g.SelectObject.argtypes=[W.HDC,W.HGDIOBJ]; u.PrintWindow.argtypes=[W.HWND,W.HDC,W.UINT]; g.GetDIBits.argtypes=[W.HDC,W.HBITMAP,W.UINT,W.UINT,C.c_void_p,C.c_void_p,W.UINT]
        d=u.GetDC(h); m=g.CreateCompatibleDC(d); b=g.CreateCompatibleBitmap(d,w,hh); g.SelectObject.restype=W.HGDIOBJ; old=g.SelectObject(m,b); r=u.PrintWindow(h,m,flag)
        class BH(C.Structure): _fields_=[('s',W.DWORD),('w',W.LONG),('h',W.LONG),('p',W.WORD),('bc',W.WORD),('c',W.DWORD),('i',W.DWORD),('x',W.LONG),('y',W.LONG),('u',W.DWORD),('im',W.DWORD)]
        H=BH(40,w,-hh,1,32,0,0,0,0,0,0); buf=C.create_string_buffer(w*hh*4); g.GetDIBits(m,b,0,hh,buf,C.byref(H),0); g.DeleteObject.argtypes=[W.HGDIOBJ]; g.DeleteDC.argtypes=[W.HDC]; u.ReleaseDC.argtypes=[W.HWND,W.HDC]; g.SelectObject(m,old); g.DeleteObject(b); g.DeleteDC(m); u.ReleaseDC(h,d); Image.frombuffer('RGB',(w,hh),buf,'raw','BGRX',0,1).save(out); return r
    def click(s,h,x,y):
        l=(int(y)<<16)|int(x); u.PostMessageW.argtypes=[W.HWND,W.UINT,W.WPARAM,W.LPARAM]
        for m,w in((0x200,0),(0x201,1),(0x202,0)): u.PostMessageW(h,m,w,l); time.sleep(.06)
    def alive(s): return k.WaitForSingleObject(s.pi.p,0)!=0
    def kill(s): k.TerminateProcess(s.pi.p,1)
    def key(s,h,*codes):
        u.PostMessageW.argtypes=[W.HWND,W.UINT,W.WPARAM,W.LPARAM]
        for c in codes: u.PostMessageW(h,0x100,c,1); u.PostMessageW(h,0x101,c,0xC0000001); time.sleep(.08)
    def close(s,h): u.PostMessageW.argtypes=[W.HWND,W.UINT,W.WPARAM,W.LPARAM]; u.PostMessageW(h,0x10,0,0)
