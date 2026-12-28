# Screen Pen

Write over any program on a Windows computer (PowerPoint, a browser, MATLAB) with a pen, a finger or the mouse. Screen Pen also has a squared page that grows as you write, and it saves pictures and PDF files.

![Screen Pen over a slide: red, blue and green ink, and the bar with the buttons at the right edge](docs/screen-pen.png)

**Download:** [ScreenPen-1.0.0-x64.msi](https://github.com/eamcmx/screen-pen/releases/download/v1.0.0/ScreenPen-1.0.0-x64.msi) (47.5 MB). All versions are on the [Releases page](https://github.com/eamcmx/screen-pen/releases).

## For IT: install it on the classroom computers

| | |
|---|---|
| Needs | 64-bit Windows 10 or 11. Python or other software is not needed |
| Installs to | `C:\Program Files\Screen Pen` (about 165 MB), with an icon on the desktop and in the Start menu for all users |
| Rights | Administrator rights for the installation only. Teachers start it with their normal account |
| Network | It uses no network, account or server, and it does not update itself |
| Saves to | Pictures: the user's Pictures folder. PDF: `Documents\Whiteboard` |
| SHA-256 | `2974a126cd895eb13b577a33bc48c56f7921392b186f242f18b885eab0dc0a9a` |
| Product code | `{9F08240F-8072-45E7-82FE-259DAF65104E}` |
| Signature | None, see [If Windows blocks it](#if-windows-blocks-it) |

### One computer

1. Download the MSI file.
2. Open **Command Prompt** with **Run as administrator** and go to the folder of the file.
3. Install it. The command shows no window and asks nothing:

   ```bat
   msiexec /i ScreenPen-1.0.0-x64.msi /qn
   ```

   Without the icon on the desktop:

   ```bat
   msiexec /i ScreenPen-1.0.0-x64.msi /qn DESKTOPICON=0
   ```

4. Check it while a user is signed in. The program opens for a second and writes a picture, a PDF and `check.txt`:

   ```bat
   start /wait "" "C:\Program Files\Screen Pen\Screen Pen.exe" --check "%TEMP%\pencheck"
   type "%TEMP%\pencheck\check.txt"
   ```

   The text must begin with `OK`. The picture shows the screen of that moment, so delete the folder `pencheck` afterwards.

A double click on the MSI file installs it too, after Windows asks for an administrator.

### All classroom computers

It is a normal MSI package for the whole computer, so the usual tools can roll it out:

- **Group Policy:** put the file in a shared folder that the computers can read. Then add it under Computer Configuration, Policies, Software Settings, Software installation, as an assigned package.
- **Intune:** add it as a line-of-business app and assign it to the group of classroom computers.
- **Configuration Manager:** create an application from the MSI file. The install command and the detection rule come from the file.

### If Windows blocks it

The file has no digital signature. SmartScreen, the antivirus or a list of allowed programs may stop it. Compare the checksum with the table above, then allow the file, or sign it with TSI's own certificate:

```bat
certutil -hashfile ScreenPen-1.0.0-x64.msi SHA256
```

### Update and remove

A higher version replaces the installed one. To remove Screen Pen:

```bat
msiexec /x ScreenPen-1.0.0-x64.msi /qn
```

Without the file, use the product code: `msiexec /x {9F08240F-8072-45E7-82FE-259DAF65104E} /qn`. Pictures and PDF files of the teachers stay.

### What has been tested

On 28 December 2026 this MSI file was installed on two clean machines at GitHub, with Windows Server 2022 and Windows Server 2025. On both, the silent installation, the icons, the self-check, the start from the desktop icon and the removal worked. The [install test](https://github.com/eamcmx/screen-pen/actions/workflows/install-test.yml) runs again for each new release.

The program itself is in use on one laptop with Windows 11. Windows 10 and the classroom computers have not been tried yet, and the tests above ran with an administrator account. So please install it on one classroom computer first, and start it there with a teacher's account.

## For teachers

Double-click **Screen Pen**. A bar appears at the right edge of the screen. With more than one screen it opens on the last one that is not the main screen, usually the projector.

| Button | What it does |
|---|---|
| **Write** / **Use** | It starts on **Write**: the pen or the mouse draws, and clicks do not reach the program below. Tap it once and it says **Use**: the ink stays, and the computer works as usual |
| Colours and lines | Five colours and four line widths |
| **Eraser** | Removes each stroke you touch |
| **Undo** | Takes back the last step, also Eraser and Clear |
| **Clear** | Removes all ink. The ink does not follow a slide, so clear it before the next one |
| **Page** | Opens a squared page. A finger, the wheel or the right mouse button moves it, and it has no end to the right and down. Tap **Page** again to go back |
| **−**, **+**, **See all** | On the squared page: zoom, and show everything you wrote |
| **Save PDF** | On the squared page: saves it in `Documents\Whiteboard`, with squares of 5 mm |
| **Picture** | Saves the screen with your writing, without the bar, in your **Pictures** folder |
| **Screen** | Moves the pen to the next screen |
| **Close** | Ends the program. A squared page that is not saved yet is saved first |

Drag the bar at the three dots to move it. A tap on the dots makes it small.

## Build it from the source

The program is `screen_pen.py` with `page_pdf.py`. To run it without the installer, on Windows with Python 3:

```powershell
pip install numpy pillow opencv-python-headless
python screen_pen.py
```

`python tests/test_screen_pen.py` tests it on a hidden desktop (it also needs `pymupdf`). `python installer/build.py` makes the MSI and the sheet for IT. It needs `pyinstaller`, `playwright`, `pymupdf` and WiX 3; the folder of WiX is set at the top of the file. Raise the version in `build.py` and `version.txt` together.

## Licences

© 2026 Emmanuel A. Merchán-Cruz. Transport and Telecommunication Institute (TSI) may install and use Screen Pen on its computers.

The parts inside have their own licences: Python, NumPy, OpenCV and Pillow in the folder `licences` of the installed program, the others in [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt).
