@echo off
rem Halo 2 enemy-count test map (03a: every on-foot enemy squad x2 actors, player shield x3).
rem   h2_count_test.cmd deploy  [level]   put <level>_count_test.map in place
rem   h2_count_test.cmd restore [level]   put the live map back
rem Level defaults to 03a_oldmombasa. The live map is kept aside as <level>.map.pre_count.
rem No parenthesised blocks: the path contains "(x86)", whose ")" would end one.
setlocal
set "LVL=%~2"
if "%LVL%"=="" set "LVL=03a_oldmombasa"
set "MAPS=%~dp0..\..\halo2\h2_maps_win64_dx11"
if /i "%~1"=="deploy" goto deploy
if /i "%~1"=="restore" goto restore
echo usage: %~nx0 deploy^|restore [level]
exit /b 1

:deploy
if not exist "%MAPS%\%LVL%_count_test.map" goto notest
if exist "%MAPS%\%LVL%.map.pre_count" goto saved
copy /y "%MAPS%\%LVL%.map" "%MAPS%\%LVL%.map.pre_count" >nul || goto nosave
:saved
copy /y "%MAPS%\%LVL%_count_test.map" "%MAPS%\%LVL%.map" >nul || goto locked
echo Test map deployed. Live %LVL% saved as %LVL%.map.pre_count
exit /b 0

:restore
if not exist "%MAPS%\%LVL%.map.pre_count" goto norestore
copy /y "%MAPS%\%LVL%.map.pre_count" "%MAPS%\%LVL%.map" >nul || goto locked
del "%MAPS%\%LVL%.map.pre_count"
echo Live %LVL% restored.
exit /b 0

:locked
echo The map is in use (a level is open in MCC): leave the level, then run this again. Nothing was deleted.
exit /b 1

:nosave
if exist "%MAPS%\%LVL%.map.pre_count" del "%MAPS%\%LVL%.map.pre_count"
echo The live map could not be saved. Nothing was changed.
exit /b 1

:notest
echo Test map missing: %LVL%_count_test.map
exit /b 1

:norestore
echo Nothing to restore - %LVL%.map.pre_count not found.
exit /b 1
