@echo off
rem graph-paper-pen entry: wy.cmd <command> <stage dir> ... (see wy.py). Set WY_PY to use another python.
set PYTHONIOENCODING=utf-8
if "%WY_PY%"=="" set "WY_PY=D:\Miniconda\envs\ag\python.exe"
"%WY_PY%" -X utf8 "%~dp0wy.py" %*
