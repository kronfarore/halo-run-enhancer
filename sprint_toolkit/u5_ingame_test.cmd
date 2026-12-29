@echo off
rem U5 in-game tests (reports\u5_ingame_tests.md): swap a staged test level into MCC and back.
rem
rem   u5_ingame_test.cmd reach      Halo: Reach, ONI: Sword Base        tests 1, 2, 6, 7d, 8
rem   u5_ingame_test.cmd rof        Halo: Reach, ONI: Sword Base        tests 2b (countable rates), 8 again, 9
rem   u5_ingame_test.cmd arena      Halo: Reach, Lone Wolf              test 2c (stations: no allies, enemies stand still)
rem   u5_ingame_test.cmd lead       Halo: Reach, Lone Wolf              test 6 (lead time on Banshees that fly a fixed line)
rem   u5_ingame_test.cmd wolf       Halo: Reach, Lone Wolf              tests 2c and 6 (stations in reach; lead time on the enemy's side)
rem   u5_ingame_test.cmd package    Halo: Reach, The Package, Bravo     test 3 (Engineer)
rem   u5_ingame_test.cmd h4         Halo 4, Requiem                     tests 5, 7a, 7c
rem   u5_ingame_test.cmd h4b        Halo 4, Requiem                     test 7c again (does the gun misfire at all)
rem   u5_ingame_test.cmd h2         Halo 2, Quarantine Zone             tests 7b, 4
rem   u5_ingame_test.cmd h3         Halo 3, The Covenant                test 6
rem   u5_ingame_test.cmd camo3      Halo 3, Cortana                     test A (the Assassins model flag: a biped, the Infection Form)
rem   u5_ingame_test.cmd camo2      Halo 2, Gravemind                   test B (the model flag on its own, squads without an order)
rem   u5_ingame_test.cmd camo2b     Halo 2, Gravemind                   test B again (a cloak shader lent to Brute, Jackal, Infection Form)
rem   u5_ingame_test.cmd camo2c     Halo 2, Gravemind                   test B, third copy (model flag on Elites; order bit on Grunts, Brutes, Jackals)
rem   u5_ingame_test.cmd camo2d     Halo 2, Gravemind                   test B, fourth copy (model flag and order bit together, as the handler writes)
rem   u5_ingame_test.cmd camo2e     Halo 2, Gravemind                   test B, fifth copy (a blank order with the camo bit beside no order; Infection Forms staged visibly)
rem   u5_ingame_test.cmd camo2f     Halo 2, Gravemind                   test B, sixth copy (the fifth with the model flag on the Infection Form)
rem   u5_ingame_test.cmd camo2g     Halo 2, Gravemind                   test B, seventh copy (the sixth with the Brute model flagged and the second camo look made stronger)
rem   u5_ingame_test.cmd heat2      Halo 2, Gravemind                   does an enemy's weapon overheat; does the table's rate scale multiply a written number (three Brutes that stand)
rem   u5_ingame_test.cmd heat3      Halo 3, Sierra 117                  does an enemy's weapon overheat (the first enemy group: a Brute and two Grunts held in place)
rem   u5_ingame_test.cmd heato      Halo 3: ODST, Tayari Plaza          does an enemy's weapon overheat (the Brute Captains of the first Phantom drop, red Plasma Rifles)
rem   u5_ingame_test.cmd heat4      Halo 4, Dawn                        does an enemy's weapon overheat (Legendary); the difficulty table's scales (Heroic); one Elite at the observation deck
rem   u5_ingame_test.cmd heat4b     Halo 4, Dawn                        does an enemy's weapon overheat, second copy (the held trigger in every element of the row)
rem   u5_ingame_test.cmd heat1      Halo 1, The Silent Cartographer     does an enemy's weapon overheat (a blue Elite, Plasma Rifle held); the difficulty table's scales (a red Elite, Needler)
rem   u5_ingame_test.cmd camo3b     Halo 3, Cortana                     test A again (shimmer or nothing drawn; the character's own cloak flag beside it)
rem   u5_ingame_test.cmd walk       Halo: Reach, Lone Wolf              test 6 on the player's side (four rifles, Elites that walk a line)
rem   u5_ingame_test.cmd walk2      Halo: Reach, Lone Wolf              test 6 again (one lead time under three Deviation Angles, one rifle at 2.0)
rem   u5_ingame_test.cmd burst      Halo: Reach, Lone Wolf              Rate Of Fire on a burst weapon (four stations)
rem   u5_ingame_test.cmd burst2     Halo: Reach, Lone Wolf              the same with decimal numbers (0.25, 1, 1.5, 2.5 pulls a second)
rem   u5_ingame_test.cmd beam       Halo: Reach, Lone Wolf              a beam at half rate: the stock Focus Rifle under Rate Of Fire 0, 15, 30, 7.5
rem   u5_ingame_test.cmd pulls      Halo: Reach, Lone Wolf              numbers above 30 on the beam; a Plasma Rifle at a tag rate of 20 under 0, 10, 13, 30 (eight stations)
rem   u5_ingame_test.cmd table      Halo: Reach, Lone Wolf              the difficulty table's rate and pause scales (played on two difficulties); does an enemy's weapon overheat
rem   u5_ingame_test.cmd restore           put back every map that was live before its test
rem   u5_ingame_test.cmd restore <kind>    put back the map of that one test
rem   u5_ingame_test.cmd status            which test copies are live right now
rem
rem The copies are built by u5_ingame_stage.py into E:\HaloBackups\u5_ingame_tests\<kind>\.
rem Installing a copy saves YOUR map to ...\live_before first (a marker in ...\installed says a
rem test copy is live, so installing twice keeps your map); restore puts it back.
rem MCC can stay open; only the level being swapped must not be running (quit to the menu).
rem Start the test from the mission menu, not from a run of the Enhancer.
setlocal EnableDelayedExpansion
set "MCC=C:\Program Files (x86)\Steam\steamapps\common\Halo The Master Chief Collection"
set "ST=E:\HaloBackups\u5_ingame_tests"
set "MODE=%~1"
set "ARG=%~2"
if /i "%MODE%"=="restore" goto restore
if /i "%MODE%"=="status"  goto status
call :rel "%MODE%"
if "%REL%"=="" (
    echo usage: %~nx0 reach^|rof^|arena^|lead^|wolf^|walk^|walk2^|burst^|burst2^|beam^|pulls^|table^|package^|h4^|h4b^|h2^|h3^|camo3^|camo3b^|camo2^|camo2b^|camo2c^|camo2d^|camo2e^|camo2f^|camo2g^|heat2^|heat3^|heato^|heat4^|heat4b^|heat1^|restore [kind]^|status
    exit /b 1
)

set "LIVE=%MCC%\%REL%"
if not exist "%ST%\%MODE%\%REL%" (
    echo %REL%: not staged - run  python sprint_toolkit\u5_ingame_stage.py %MODE%  first
    exit /b 1
)
rem no marker = the live map is the user's own (maybe patched since the last test): save it afresh
if not exist "%ST%\installed\%REL%.txt" (
    for %%D in ("%ST%\live_before\%REL%") do if not exist "%%~dpD" mkdir "%%~dpD"
    copy /y "%LIVE%" "%ST%\live_before\%REL%" >nul || goto locked
    echo %REL%: your map saved to %ST%\live_before
)
copy /y "%ST%\%MODE%\%REL%" "%LIVE%" >nul || goto locked
for %%D in ("%ST%\installed\%REL%.txt") do if not exist "%%~dpD" mkdir "%%~dpD"
echo %MODE%> "%ST%\installed\%REL%.txt"
echo %REL%: test copy "%MODE%" installed. Start the mission from the mission menu.
exit /b 0

:restore
set FAILED=0
if not "%ARG%"=="" (
    call :rel "%ARG%"
    if "!REL!"=="" (
        echo unknown test "%ARG%"
        exit /b 1
    )
    call :one "!REL!"
    exit /b !FAILED!
)
for %%M in (
    "haloreach\maps\m20.map"
    "haloreach\maps\m60.map"
    "haloreach\maps\m70_bonus.map"
    "halo4\maps\m020.map"
    "halo2\h2_maps_win64_dx11\06b_floodzone.map"
    "halo3\maps\100_citadel.map"
    "halo3\maps\110_hc.map"
    "halo3\maps\010_jungle.map"
    "halo3odst\maps\sc100.map"
    "halo4\maps\m10_crash.map"
    "halo1\maps\b30.map"
    "halo2\h2_maps_win64_dx11\07a_highcharity.map"
) do call :one "%%~M"
if "%FAILED%"=="0" (echo Done: restore.) else (echo %FAILED% map^(s^) could not be written - is that level running? Quit to the menu and run restore again.)
exit /b %FAILED%

:one
set "R=%~1"
if not exist "%ST%\installed\%R%.txt" (
    echo   %R%: no test copy live, left as it is
    exit /b 0
)
if not exist "%ST%\live_before\%R%" (
    echo   %R%: NO saved map - copy it from E:\HaloBaselines by hand
    set /a FAILED+=1
    exit /b 0
)
copy /y "%ST%\live_before\%R%" "%MCC%\%R%" >nul || (set /a FAILED+=1 & echo   FAILED %R% - is that level running? & exit /b 0)
del "%ST%\installed\%R%.txt"
echo   %R%: restored
exit /b 0

:status
for %%M in (
    "haloreach\maps\m20.map"
    "haloreach\maps\m60.map"
    "haloreach\maps\m70_bonus.map"
    "halo4\maps\m020.map"
    "halo2\h2_maps_win64_dx11\06b_floodzone.map"
    "halo3\maps\100_citadel.map"
    "halo3\maps\110_hc.map"
    "halo3\maps\010_jungle.map"
    "halo3odst\maps\sc100.map"
    "halo4\maps\m10_crash.map"
    "halo1\maps\b30.map"
    "halo2\h2_maps_win64_dx11\07a_highcharity.map"
) do (
    if exist "%ST%\installed\%%~M.txt" (
        set /p K=<"%ST%\installed\%%~M.txt"
        echo   %%~M: test copy "!K!" is LIVE
    ) else (
        echo   %%~M: your own map
    )
)
exit /b 0

:rel
set "REL="
if /i "%~1"=="reach"   set "REL=haloreach\maps\m20.map"
if /i "%~1"=="rof"     set "REL=haloreach\maps\m20.map"
if /i "%~1"=="package" set "REL=haloreach\maps\m60.map"
if /i "%~1"=="arena"   set "REL=haloreach\maps\m70_bonus.map"
if /i "%~1"=="lead"    set "REL=haloreach\maps\m70_bonus.map"
if /i "%~1"=="wolf"    set "REL=haloreach\maps\m70_bonus.map"
if /i "%~1"=="walk"    set "REL=haloreach\maps\m70_bonus.map"
if /i "%~1"=="walk2"   set "REL=haloreach\maps\m70_bonus.map"
if /i "%~1"=="burst"   set "REL=haloreach\maps\m70_bonus.map"
if /i "%~1"=="burst2"  set "REL=haloreach\maps\m70_bonus.map"
if /i "%~1"=="beam"    set "REL=haloreach\maps\m70_bonus.map"
if /i "%~1"=="pulls"   set "REL=haloreach\maps\m70_bonus.map"
if /i "%~1"=="table"   set "REL=haloreach\maps\m70_bonus.map"
if /i "%~1"=="h4b"     set "REL=halo4\maps\m020.map"
if /i "%~1"=="h4"      set "REL=halo4\maps\m020.map"
if /i "%~1"=="h2"      set "REL=halo2\h2_maps_win64_dx11\06b_floodzone.map"
if /i "%~1"=="h3"      set "REL=halo3\maps\100_citadel.map"
if /i "%~1"=="camo3"   set "REL=halo3\maps\110_hc.map"
if /i "%~1"=="camo3b"  set "REL=halo3\maps\110_hc.map"
if /i "%~1"=="camo2"   set "REL=halo2\h2_maps_win64_dx11\07a_highcharity.map"
if /i "%~1"=="camo2b"  set "REL=halo2\h2_maps_win64_dx11\07a_highcharity.map"
if /i "%~1"=="camo2c"  set "REL=halo2\h2_maps_win64_dx11\07a_highcharity.map"
if /i "%~1"=="camo2d"  set "REL=halo2\h2_maps_win64_dx11\07a_highcharity.map"
if /i "%~1"=="camo2e"  set "REL=halo2\h2_maps_win64_dx11\07a_highcharity.map"
if /i "%~1"=="camo2f"  set "REL=halo2\h2_maps_win64_dx11\07a_highcharity.map"
if /i "%~1"=="camo2g"  set "REL=halo2\h2_maps_win64_dx11\07a_highcharity.map"
if /i "%~1"=="heat2"   set "REL=halo2\h2_maps_win64_dx11\07a_highcharity.map"
if /i "%~1"=="heat3"   set "REL=halo3\maps\010_jungle.map"
if /i "%~1"=="heato"   set "REL=halo3odst\maps\sc100.map"
if /i "%~1"=="heat4"   set "REL=halo4\maps\m10_crash.map"
if /i "%~1"=="heat4b"  set "REL=halo4\maps\m10_crash.map"
if /i "%~1"=="heat1"   set "REL=halo1\maps\b30.map"
exit /b 0

:locked
echo %REL%: could not be written - is that level running? Quit to the menu and run this again.
exit /b 1
