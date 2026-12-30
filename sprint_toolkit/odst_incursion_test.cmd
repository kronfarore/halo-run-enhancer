@echo off
rem ODST Incursion behaviour test map (odst_incursion_test.py: Flood, Elites, Sentinels at the start, god shield, carbine cheat, run x2).
rem   odst_incursion_test.cmd deploy  [level]   put <level>_incursion_test.map in place
rem   odst_incursion_test.cmd restore [level]   put the live map back
rem Level defaults to sc120 (Kizingo Boulevard). The live map is kept aside as <level>.map.pre_incursion.
rem No parenthesised blocks: the path contains "(x86)", whose ")" would end one.
setlocal
set "LVL=%~2"
if "%LVL%"=="" set "LVL=sc120"
set "MAPS=%~dp0..\..\halo3odst\maps"
if /i "%~1"=="deploy" goto deploy
if /i "%~1"=="restore" goto restore
echo usage: %~nx0 deploy^|restore [level]
exit /b 1

:deploy
if not exist "%MAPS%\%LVL%_incursion_test.map" goto notest
if exist "%MAPS%\%LVL%.map.pre_incursion" goto saved
copy /y "%MAPS%\%LVL%.map" "%MAPS%\%LVL%.map.pre_incursion" >nul || goto nosave
:saved
copy /y "%MAPS%\%LVL%_incursion_test.map" "%MAPS%\%LVL%.map" >nul || goto locked
echo Test map deployed. Live %LVL% saved as %LVL%.map.pre_incursion
exit /b 0

:restore
if not exist "%MAPS%\%LVL%.map.pre_incursion" goto norestore
copy /y "%MAPS%\%LVL%.map.pre_incursion" "%MAPS%\%LVL%.map" >nul || goto locked
del "%MAPS%\%LVL%.map.pre_incursion"
echo Live %LVL% restored.
exit /b 0

:nosave
if exist "%MAPS%\%LVL%.map.pre_incursion" del "%MAPS%\%LVL%.map.pre_incursion"
echo The live map could not be saved. Nothing was changed.
exit /b 1

:locked
echo The map is in use (a level is open in MCC): leave the level, then run this again. Nothing was deleted.
exit /b 1

:notest
echo Test map missing: %LVL%_incursion_test.map
exit /b 1

:norestore
echo Nothing to restore - %LVL%.map.pre_incursion not found.
exit /b 1
