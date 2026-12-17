@echo off
rem Halo 2 Incursion behaviour test (h2_incursion_test.py): Cairo Station's first four waves turned into
rem Flood, Sentinels, Jackals, Brutes, a Hunter and Enforcers; god shield, Carbine cheat, run x2. CLASSIC graphics.
rem   h2_incursion_test.cmd deploy    put the test map live (the live 01b is backed up on E: first)
rem   h2_incursion_test.cmd restore   put the live 01b back
rem No parenthesised blocks: the path contains "(x86)", whose ")" would end one.
setlocal
if /i "%~1"=="deploy" goto run
if /i "%~1"=="restore" goto run
echo usage: %~nx0 deploy^|restore
exit /b 1

:run
python "%~dp0h2_incursion_test.py" %~1 || goto failed
exit /b 0

:failed
echo Did not finish. If a level is open in MCC, leave the level and run this again. Nothing was deleted.
exit /b 1
