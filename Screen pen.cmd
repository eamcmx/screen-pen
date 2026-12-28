@echo off
rem Opens the screen pen without a console window. A number after the name chooses the screen: "Screen pen.cmd" 1
start "" pythonw "%~dp0screen_pen.py" %*
