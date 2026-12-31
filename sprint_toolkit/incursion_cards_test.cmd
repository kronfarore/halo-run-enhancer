@echo off
rem Incursion wiring test (incursion_cards_test.py: the real species_swap pass on a baseline, god shield, cheat at the markers).
rem   incursion_cards_test.cmd deploy  halo3 010_jungle   put <level>_cards_test.map in place
rem   incursion_cards_test.cmd restore halo3 010_jungle   put the live map back
rem The live map is kept aside as <level>.map.pre_cards while the test is deployed.
rem No parenthesised blocks: the path contains "(x86)", whose ")" would end one.
setlocal
set "MAPS=%~dp0..\..\%~2\maps"
set "LVL=%~3"
if "%LVL%"=="" goto usage
if /i "%~1"=="deploy" goto deploy
if /i "%~1"=="restore" goto restore
:usage
echo usage: %~nx0 deploy^|restore ^<game folder^> ^<level^>
exit /b 1

:deploy
if not exist "%MAPS%\%LVL%_cards_test.map" goto notest
if exist "%MAPS%\%LVL%.map.pre_cards" goto saved
copy /y "%MAPS%\%LVL%.map" "%MAPS%\%LVL%.map.pre_cards" >nul || goto nosave
:saved
copy /y "%MAPS%\%LVL%_cards_test.map" "%MAPS%\%LVL%.map" >nul || goto locked
echo Test map deployed. Live %LVL% saved as %LVL%.map.pre_cards
exit /b 0

:restore
if not exist "%MAPS%\%LVL%.map.pre_cards" goto norestore
copy /y "%MAPS%\%LVL%.map.pre_cards" "%MAPS%\%LVL%.map" >nul || goto locked
del "%MAPS%\%LVL%.map.pre_cards"
echo Live %LVL% restored.
exit /b 0

:nosave
if exist "%MAPS%\%LVL%.map.pre_cards" del "%MAPS%\%LVL%.map.pre_cards"
echo The live map could not be saved. Nothing was changed.
exit /b 1

:locked
echo The map is in use (a level is open in MCC): leave the level, then run this again. Nothing was deleted.
exit /b 1

:notest
echo No test map %LVL%_cards_test.map -- build it first (incursion_cards_test.py).
exit /b 1

:norestore
echo Nothing to restore: %LVL%.map.pre_cards is not there.
exit /b 1
