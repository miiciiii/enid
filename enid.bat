@echo off
REM ENID - Main wrapper for enid commands
REM This batch file intercepts the 'jump' command to enable CD functionality

REM Check if first argument is 'jump'
if /i "%1"=="jump" goto jump_command

REM For all other commands, pass through to enid-py.exe
enid-py.exe %*
goto :eof

:jump_command
REM Delete old temp file if it exists
set JUMP_FILE=%TEMP%\enid_jump_path.tmp
if exist "%JUMP_FILE%" del "%JUMP_FILE%" 2>nul

REM Run enid-py.exe jump with all arguments (output goes directly to console)
enid-py.exe jump %2 %3 %4 %5 %6 %7 %8 %9

REM Read the path from temp file if it was created
set "JUMP_PATH="
if exist "%JUMP_FILE%" (
    set /p JUMP_PATH=<"%JUMP_FILE%"
    del "%JUMP_FILE%" 2>nul
)

REM Change directory if a path was selected
if defined JUMP_PATH (
    cd /d "%JUMP_PATH%"
)
