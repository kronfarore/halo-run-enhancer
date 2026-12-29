"""Back up the weapon-port work to F:, separately from the map baselines on E:.

What a port actually consists of is spread over three places, and losing any one of them
means rebuilding it from scratch:
  * the EK source tags and data the weapon is built from (its own tags, plus the SHARED
    tags a port had to edit -- the HUD message-icon sheet is the dangerous one, because
    tool rewrites it in place and a fresh EK install would silently lose the SAW's icon),
  * the built cache file, which is the only artifact co-op partners can be given, and
  * the build scripts and the catalog the patcher reads.

    python port_backup.py --game h1|h2|h3|odst|reach|h4 [--label saw-h2] [--no-maps]

`--game` picks which port is backed up; `--no-maps` skips the cache files, which are
the slow part and are only worth keeping when a built map exists.
"""
import argparse, datetime, filecmp, glob, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
F = 'F:' + os.sep
HCEEK = os.path.join(F, 'SteamLibrary', 'steamapps', 'common', 'HCEEK')
H2EK = os.path.join(F, 'SteamLibrary', 'steamapps', 'common', 'H2EK')
H3EK = os.path.join(F, 'SteamLibrary', 'steamapps', 'common', 'H3EK')
E_BACKUPS = os.path.join('E:' + os.sep, 'HaloBackups')
TOOL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join('C:' + os.sep, 'Program Files (x86)', 'Steam', 'steamapps', 'common',
                    'Halo The Master Chief Collection')
ROOT = os.path.join(F, 'HaloPortBackups')
B = os.sep

# (source, destination inside the backup, is_dir)
TREES = [
    (os.path.join(HCEEK, 'tags', 'weapons', 'saw'), 'tags/weapons/saw', True),
    (os.path.join(HCEEK, 'data', 'weapons', 'saw'), 'data/weapons/saw', True),
]
# shared tags a port EDITS IN PLACE -- these are the ones a reinstall quietly reverts
SHARED = [
    (os.path.join(HCEEK, 'tags', 'ui', 'hud', 'bitmaps', 'combined', 'hud_msg_icons.bitmap'),
     'shared/hud_msg_icons.bitmap'),
    (os.path.join(HERE, 'hud_msg_icons.bitmap.stock'), 'shared/hud_msg_icons.bitmap.stock'),
]
MAPS = [
    (os.path.join(HCEEK, 'maps', 'a10.map'), 'maps/a10.map'),
]
FILES = [
    (os.path.join(TOOL, 'weapon_ports_catalog.json'), 'catalog/weapon_ports_catalog.json'),
    (os.path.join(HERE, 'balance_SAW_Halo4_to_Halo1.json'), 'catalog/balance_SAW_Halo4_to_Halo1.json'),
    (os.path.join(HERE, 'balance_SAW_Halo4_to_Halo3.json'), 'catalog/balance_SAW_Halo4_to_Halo3.json'),
    (os.path.join(HERE, 'balance_SAW_Halo4_to_Halo3_mgvel.json'), 'catalog/balance_SAW_Halo4_to_Halo3_mgvel.json'),
    (os.path.join(HERE, 'balance_SAW_Halo4_to_Halo2.json'), 'catalog/balance_SAW_Halo4_to_Halo2.json'),
]
SCRIPTS = ('port_refs_audit.py', 'saw_build.py', 'saw_to_jms.py', 'saw_shaders.py', 'saw_weapon.py', 'saw_anims.py',
           'saw_port_values.py', 'saw_scenario.py', 'ammo_meter.py', 'make_icon.py',
           'add_msg_icon.py', 'h4_bitmap.py', 'h4_rm.py', 'balance_compare.py',
           'balance_port.py', 'make_port_catalog.py', 'tagvals.py', 'ammo_pickups_scan.py',
           'port_backup.py', 'port_families.json', 'check_families.py',
           'saw_h3_bench.py', 'h3tag.py', 'h3_make_saw.py',
           'h3_weapon_census.py', 'h3_tagtable_probe.py', 'h3_install_saw.py',
           'h3_apply_saw_numbers.py', 'h3_saw_tag_numbers.py', 'make_port_catalog_h3.py', 'h3_verify_magazine.py', 'saw_to_jms_h3.py', 'h3_saw_wire_model.py', 'h3_saw_textures.py',
           'h3_saw_world_model.py', 'h3_saw_world_revert.py',
           'h1_weapon_ring.py', 'h1_b40_survey.py', 'h3_saw_fix_region.py', 'h3_chunk_check.py', 'jms_add_colour.py')


# --- per game -------------------------------------------------------------------------
# Halo 1's lists are the originals, unchanged. Halo 2's port is spread wider: it owns tags
# under two character folders as well as its own, it creates five HUD bitmaps in Bungie's
# own folders, and it EDITS EIGHT FONTS IN PLACE -- a fresh H2EK would silently take the
# SAW's pickup glyph back out, which is the same trap Halo 1's message-icon sheet is.
SAW2 = os.path.join('objects', 'weapons', 'rifle', 'saw')
FP2 = os.path.join('fp', 'weapons', 'rifle', 'fp_saw')
HUD2 = os.path.join('ui', 'hud', 'bitmaps', 'new_hud')

H2_TREES = [
    (os.path.join(H2EK, 'tags', SAW2), 'tags/objects/weapons/rifle/saw', True),
    (os.path.join(H2EK, 'data', SAW2), 'data/objects/weapons/rifle/saw', True),
    (os.path.join(H2EK, 'tags', 'objects', 'characters', 'masterchief', FP2),
     'tags/objects/characters/masterchief/fp_saw', True),
    (os.path.join(H2EK, 'tags', 'objects', 'characters', 'dervish', FP2),
     'tags/objects/characters/dervish/fp_saw', True),
    (os.path.join(H2EK, 'h2_fonts'), 'shared/h2_fonts', True),
    (os.path.join(E_BACKUPS, 'h2_fonts'), 'shared/h2_fonts.stock', True),
]
H2_SHARED = [
    (os.path.join(H2EK, 'tags', 'ui', 'hud', 'saw.new_hud_definition'),
     'tags/ui/hud/saw.new_hud_definition'),
    (os.path.join(H2EK, 'tags', HUD2, 'meters', 'saw_meter.bitmap'),
     'tags/ui/hud/saw_meter.bitmap'),
    (os.path.join(H2EK, 'tags', HUD2, 'backgrounds', 'saw_bkd.bitmap'),
     'tags/ui/hud/saw_bkd.bitmap'),
    (os.path.join(H2EK, 'tags', HUD2, 'crosshairs', 'saw_reticle.bitmap'),
     'tags/ui/hud/saw_reticle.bitmap'),
    (os.path.join(H2EK, 'tags', HUD2, 'saw_backpack.bitmap'),
     'tags/ui/hud/saw_backpack.bitmap'),
    (os.path.join(H2EK, 'tags', HUD2, 'scope_masks', 'saw_blank.bitmap'),
     'tags/ui/hud/saw_blank.bitmap'),
    (os.path.join(H2EK, 'data', HUD2, 'meters', 'saw_meter.tif'),
     'data/ui/hud/saw_meter.tif'),
    (os.path.join(H2EK, 'data', HUD2, 'backgrounds', 'saw_bkd.tif'),
     'data/ui/hud/saw_bkd.tif'),
    (os.path.join(H2EK, 'data', HUD2, 'crosshairs', 'saw_reticle.tif'),
     'data/ui/hud/saw_reticle.tif'),
    (os.path.join(H2EK, 'data', HUD2, 'saw_backpack.tif'), 'data/ui/hud/saw_backpack.tif'),
    # the H4 render dump the geometry is built from: re-exportable, but it took finding
    # once and it lived in %TEMP% until it nearly did not exist at all
    (os.path.join(H3EK, 'storm_lmg_rm.xml'), 'source/storm_lmg_rm.xml'),
]
H2_FILES = [
    (os.path.join(TOOL, 'weapon_ports_catalog.json'), 'catalog/weapon_ports_catalog.json'),
    (os.path.join(HERE, 'balance_SAW_Halo4_to_Halo2.json'),
     'catalog/balance_SAW_Halo4_to_Halo2.json'),
    (os.path.join(HERE, 'PORTING.md'), 'catalog/PORTING.md'),
]
H2_SCRIPTS = ('port_refs_audit.py', 'saw_to_jms_h2.py', 'h2_jms.py', 'h2_jms_preview.py', 'h2_tagref.py',
              'h2_tagfield.py', 'h2_loosetag.py', 'h2_batch.py',
              'h2_saw_textures.py', 'h2_saw_weapon.py', 'h2_saw_numbers.py',
              'h2_saw_collision.py', 'h2_saw_meter.py', 'h2_saw_hud_plate.py',
              'h2_saw_reticle.py', 'h2_saw_scope.py', 'h2_saw_glyph.py',
              'h2_saw_messages.py', 'h2_saw_animations.py', 'h2_saw_place.py',
              'h2_anim.py', 'h2_anim_retime.py', 'h2_font.py', 'h2_font_add.py',
              'h4_bitmap.py', 'h4_rm.py', 'h3_weapon_glyph.py',
              'make_port_catalog_h2.py', 'port_backup.py', 'PORTING.md')

# Reach, through HREK. The render model and both species' first-person graphs are
# FOUNDRY exports: the .blend files and sidecars under data\ are the source, so the data
# tree is kept whole. The shared tags the port edits in place are the chud, the new meter
# sheet, and hud_messages (tag and its .txt source); the icon lives in the LIVE font
# packages in the game folder, kept next to their pre-port copies from E:.
HREK = os.path.join(F, 'SteamLibrary', 'steamapps', 'common', 'HREK')
SAWR = os.path.join('objects', 'weapons', 'rifle', 'saw')
REACH_TREES = [
    (os.path.join(HREK, 'tags', SAWR), 'tags/objects/weapons/rifle/saw', True),
    (os.path.join(HREK, 'data', SAWR), 'data/objects/weapons/rifle/saw', True),
    (os.path.join(GAME, 'haloreach', 'maps', 'fonts'), 'shared/fonts_live', True),
    (os.path.join(E_BACKUPS, 'reach_live_fonts'), 'shared/fonts.stock', True),
    # the SAW's own sounds (reach_saw_sounds.py): sound tags + source wavs
    (os.path.join(HREK, 'tags', 'sound', 'weapons', 'saw_port'), 'tags/sound/weapons/saw_port', True),
    (os.path.join(HREK, 'data', 'sound', 'weapons', 'saw_port'), 'data/sound/weapons/saw_port', True),
]
REACH_SHARED = [
    # the SAW's FMOD bank, as built by the kit and as installed beside the stock sfx.fsb
    (os.path.join(HREK, 'fmod', 'pc', 'sfx.saw.fsb'), 'fmod/pc/sfx.saw.fsb'),
    (os.path.join(HREK, 'fmod', 'pc', 'sfx.saw.fsb.info'), 'fmod/pc/sfx.saw.fsb.info'),
    (os.path.join(HREK, 'tags', 'ui', 'chud', 'saw.chud_definition'),
     'tags/ui/chud/saw.chud_definition'),
    (os.path.join(HREK, 'tags', 'ui', 'chud', 'bitmaps', 'saw_ballistic_meter.bitmap'),
     'tags/ui/chud/bitmaps/saw_ballistic_meter.bitmap'),
    (os.path.join(HREK, 'tags', 'ui', 'hud', 'hud_messages.multilingual_unicode_string_list'),
     'tags/ui/hud/hud_messages.multilingual_unicode_string_list'),
    (os.path.join(HREK, 'data', 'ui', 'hud', 'hud_messages.txt'), 'data/ui/hud/hud_messages.txt'),
    # the SAW is PLACED in m20 by hand in Sapien -- the only copy of that work
    (os.path.join(HREK, 'tags', 'levels', 'solo', 'm20', 'm20.scenario'),
     'tags/levels/solo/m20/m20.scenario'),
]
REACH_FILES = [
    (os.path.join(TOOL, 'weapon_ports_catalog.json'), 'catalog/weapon_ports_catalog.json'),
    (os.path.join(HERE, 'balance_SAW_Halo4_to_HaloReach.json'),
     'catalog/balance_SAW_Halo4_to_HaloReach.json'),
    (os.path.join(HERE, 'PORTING.md'), 'catalog/PORTING.md'),
]
REACH_MAPS = [
    (os.path.join(GAME, 'haloreach', 'maps', 'm20.map'), 'maps/m20.map'),
]
REACH_SCRIPTS = ('reach_saw_sounds.py', 'saw_port_audio.py', 'port_sound_refs.py', 'h4_wwise.py', 'port_refs_audit.py', 'h3_kit.py', 'h3tag.py', 'h3_make_saw.py', 'saw_to_jms_h3.py',
                 'saw_port_values.py', 'reach_ek_build.py', 'reach_saw_wire_model.py',
                 'reach_saw_textures.py', 'reach_saw_tag_numbers.py',
                 'make_port_catalog_reach.py', 'h3_saw_chud.py', 'reach_meter_art.py',
                 'h3_port_messages.py', 'h3_weapon_glyph.py', 'h3_font_package.py',
                 'h3_font_codec.py', 'h3_font_repack.py', 'h3_saw_animations.py',
                 'foundry_setup.py', 'reach_foundry_saw.py', 'reach_foundry_fp_probe.py',
                 'reach_foundry_fp_retime.py', 'reach_node_names.py', 'reach_donor_mesh.py',
                 'reach_saw_bisect.py', 'port_backup.py', 'PORTING.md')

# Halo 4 as the TARGET (the H4 port kit, first weapon Reach's Focus Rifle): the port's
# tags and its Foundry source live under H4EK; the source textures Foundry extracted sit
# in HREK's data folder.
H4EK = os.path.join(F, 'SteamLibrary', 'steamapps', 'common', 'H4EK')
FOCUS = os.path.join('objects', 'weapons', 'rifle', 'focus_rifle')
H4_TREES = [
    (os.path.join(H4EK, 'tags', FOCUS), 'tags/objects/weapons/rifle/focus_rifle', True),
    (os.path.join(H4EK, 'data', FOCUS), 'data/objects/weapons/rifle/focus_rifle', True),
    (os.path.join(HREK, 'data', FOCUS), 'source/hrek_data_focus_rifle', True),
    (os.path.join(H4EK, 'tags', 'objects', 'characters', 'storm_fp', 'weapons', 'rifle',
                  'fp_focus_rifle'), 'tags/objects/characters/storm_fp/fp_focus_rifle', True),
    (os.path.join(H4EK, 'data', 'objects', 'characters', 'storm_fp', 'weapons', 'rifle',
                  'fp_focus_rifle'), 'data/objects/characters/storm_fp/fp_focus_rifle', True),
    # the port's OWN sound tags (h4_make_port_weapon.make_sound_tags) and soundbank tag
    (os.path.join(H4EK, 'tags', 'sound', 'weapons', 'focus_rifle', 'port'),
     'tags/sound/weapons/focus_rifle/port', True),
    # the built Wwise bank port_sounds.py installs (also committed in the repo)
    (os.path.join(TOOL, 'port_sounds', 'halo4'), 'port_sounds/halo4', True),
    # the port's own HUD screen, Reach scope template and scope bitmaps
    (os.path.join(H4EK, 'tags', 'ui', 'hud', 'weapons', 'covenant', 'focus_rifle'),
     'tags/ui/hud/weapons/covenant/focus_rifle', True),
    (os.path.join(H4EK, 'data', 'ui', 'hud', 'weapons', 'covenant', 'focus_rifle'),
     'data/ui/hud/weapons/covenant/focus_rifle', True),
]
H4_FILES = [
    # tool-root modules the port relies on at patch time (icons, sound bank)
    (os.path.join(TOOL, 'port_glyphs.py'), 'tool/port_glyphs.py'),
    (os.path.join(TOOL, 'port_glyphs.json'), 'tool/port_glyphs.json'),
    (os.path.join(TOOL, 'port_sounds.py'), 'tool/port_sounds.py'),
    (os.path.join(TOOL, 'weapon_ports_catalog.json'), 'catalog/weapon_ports_catalog.json'),
    (os.path.join(HERE, 'balance_Focus_Rifle_HaloReach_to_Halo4.json'),
     'catalog/balance_Focus_Rifle_HaloReach_to_Halo4.json'),
    (os.path.join(HERE, 'PORTING.md'), 'catalog/PORTING.md'),
]
# shared files the H4 port EDITS IN PLACE: the two string lists (fr_* pickup lines,
# focus_rifle_icon) as tags and as source text in every language folder, and the LIVE icon
# font packages carrying the port's glyph U+E1F6 (h4_weapon_glyph.py) -- a Steam update
# or verify restores the stock packages, and an EK reinstall the stock string lists.
H4_SHARED = [
    (os.path.join(H4EK, 'tags', 'ui', 'strings', n + '.multilingual_unicode_string_list'),
     'tags/ui/strings/%s.multilingual_unicode_string_list' % n) for n in ('ingame', 'weapons')
] + [
    (os.path.join(H4EK, d, 'ui', 'strings', n + '.txt'), '%s/ui/strings/%s.txt' % (d, n))
    for d in ['data'] + ['data_' + x for x in ('chs', 'cht', 'de', 'dk', 'fi', 'fr', 'it',
                                               'jpn', 'kor', 'mx', 'nl', 'no', 'pl', 'pt',
                                               'ru', 'sp')]
    for n in ('ingame', 'weapons')
] + [
    (os.path.join(GAME, 'halo4', 'maps', 'fonts', f), 'live_fonts/' + f)
    for f in ('font_package_icon.bin', 'font_package_icon_x2.bin',
              'font_package_icon_x3.bin', 'font_package_icon_x4.bin')
]
H4_SHARED.append((os.path.join(H4EK, 'tags', 'sound', 'soundbanks', 'weapons_covenant',
                               'port_focus_rifle.soundbank'),
                  'tags/sound/soundbanks/weapons_covenant/port_focus_rifle.soundbank'))
H4_MAPS = [
    (os.path.join(GAME, 'halo4', 'maps', 'm30_cryptum.map'), 'maps/m30_cryptum.map'),
]
H4_SCRIPTS = ('port_refs_audit.py', 'h4_weapon_diff.py', 'h4_cusc_dump.py', 'reach_effect_tints.py',
              'h3tag.py', 'foundry_setup.py', 'h4_foundry_port.py', 'h4_port_materials.py',
              'h4_make_port_weapon.py', 'h4_weapon_refs.py', 'h4_tag_numbers.py', 'balance_port.py',
              'h4_map_poke.py', 'h4_fp_jump.py', 'h4_fp_graph.py', 'h4_beam_look.py', 'h4_port_messages.py',
              'h4_mesh_dump.py', 'h4_weapon_glyph.py', 'h4_hud_icon.py', 'h3_font_repack.py', 'h3_font_codec.py',
              'h3_weapon_glyph.py', 'h4_reach_scope_art.py', 'h4_reach_scope.py',
              'h4_muzzle_recolor.py', 'h4_muzzle_tags.py', 'h4_wwise.py', 'h4_sound_test.py',
              'h4_sound_bank.py',
              'make_port_catalog_h4.py', 'port_backup.py', 'PORTING.md')

# --- STEP 10, the SAW's OWN SOUNDS (2026-10-05), in every SAW profile -----------------
# The Halo 4 source audio (h4_wwise.py --extract + saw_port_audio.py) sits in H4EK\temp,
# which nothing else keeps; each kit's sound tags + the wavs/mixes they were imported
# from; and the tool-root modules + Halo 1 bank audio the patcher installs from.
H3ODSTEK = os.path.join(F, 'SteamLibrary', 'steamapps', 'common', 'H3ODSTEK')
H4EK_TEMP = os.path.join(F, 'SteamLibrary', 'steamapps', 'common', 'H4EK', 'temp')
SND = os.path.join('sound', 'weapons', 'saw_port')
SOUND_SOURCE = [(os.path.join(H4EK_TEMP, 'saw_sounds'), 'source/h4_saw_sounds', True),
                (os.path.join(H4EK_TEMP, 'saw_port_audio'), 'source/h4_saw_port_audio', True)]
SOUND_FILES = [(os.path.join(TOOL, m), 'tool/' + m) for m in ('port_volume.py', 'port_sounds.py', 'h1_fsb.py')]
SOUND_SCRIPTS = ('h4_wwise.py', 'saw_port_audio.py', 'saw_port_foley.py', 'port_sound_levels.py',
                 'graph_sound_events.py', 'port_sound_refs.py', 'h3tag.py')


def sound_trees(ek):
    return [(os.path.join(ek, 'tags', SND), 'tags/sound/weapons/saw_port', True),
            (os.path.join(ek, 'data', SND), 'data/sound/weapons/saw_port', True)]


TREES += sound_trees(HCEEK) + SOUND_SOURCE + [
    (os.path.join(TOOL, 'port_sounds', 'halo1'), 'tool/port_sounds/halo1', True)]
FILES += SOUND_FILES
SCRIPTS += SOUND_SCRIPTS + ('h1_saw_sounds.py', 'h1_saw_tone.py', 'h1_rebuild_all.py')
H2_TREES += sound_trees(H2EK) + SOUND_SOURCE
H2_FILES += SOUND_FILES
H2_SCRIPTS += SOUND_SCRIPTS + ('h2_saw_sounds.py',)
REACH_TREES += SOUND_SOURCE
REACH_FILES += SOUND_FILES
REACH_SCRIPTS += SOUND_SCRIPTS + ('saw_port_sounds.py', 'fsb5_merge.py', 'reach_sound_suffix.py')


# Halo 3 and ODST had NO profile until 2026-10-05: the SAW's own folder (weapon, graphs,
# effects), its sounds + FMOD bank (step 10), and the SHARED files steps 7/8 edit in place
# -- the chud and its bitmap sheets (meter, schematic, sprite boxes), hud_messages (tag +
# its .txt in every language), the live icon font packages and MCC's loose localization
# .bin files (each beside its pre-port copy on E:), and the scenario the SAW is PLACED in
# by hand (Sapien + starting profile).
def h3_family(ek, mcc_folder, maps, loc_game, short, scenario):
    trees = [(os.path.join(ek, 'tags', 'objects', 'weapons', 'rifle', 'saw'),
              'tags/objects/weapons/rifle/saw', True)] + sound_trees(ek) + SOUND_SOURCE + [
        (os.path.join(ek, 'tags', 'ui', 'chud', 'bitmaps'), 'tags/ui/chud/bitmaps', True),
        (os.path.join(GAME, mcc_folder, 'maps', 'fonts'), 'shared/fonts_live', True),
        (os.path.join(E_BACKUPS, '%s_live_fonts' % short), 'shared/fonts.stock', True)]
    shared = [(os.path.join(ek, 'fmod', 'pc', 'sfx.saw.fsb' + x), 'fmod/pc/sfx.saw.fsb' + x)
              for x in ('', '.info')] + [
        (os.path.join(ek, 'tags', 'ui', 'chud', 'saw.chud_definition'),
         'tags/ui/chud/saw.chud_definition'),
        (os.path.join(ek, 'tags', 'ui', 'hud', 'hud_messages.multilingual_unicode_string_list'),
         'tags/ui/hud/hud_messages.multilingual_unicode_string_list'),
        (os.path.join(ek, 'tags', *scenario.split('/')), 'tags/' + scenario)]
    for d in sorted(glob.glob(os.path.join(ek, 'data*'))):           # data + data_<lang>
        p = os.path.join(d, 'ui', 'hud', 'hud_messages.txt')
        if os.path.exists(p):
            shared.append((p, '%s/ui/hud/hud_messages.txt' % os.path.basename(d)))
    loc = os.path.join(GAME, 'data', 'UI', 'Localization')
    for f in sorted(glob.glob(os.path.join(loc, '*_%s.bin' % loc_game))):
        shared.append((f, 'shared/localization/' + os.path.basename(f)))
        shared.append((os.path.join(E_BACKUPS, 'mcc_localization', os.path.basename(f)),
                       'shared/localization.stock/' + os.path.basename(f)))
    files = [(os.path.join(TOOL, 'weapon_ports_catalog.json'), 'catalog/weapon_ports_catalog.json'),
             (os.path.join(HERE, 'PORTING.md'), 'catalog/PORTING.md')] + SOUND_FILES
    return trees, shared, files, [(os.path.join(GAME, mcc_folder, 'maps', m + '.map'),
                                   'maps/%s.map' % m) for m in maps]


H3_SCRIPTS = SOUND_SCRIPTS + ('saw_port_sounds.py', 'fsb5_merge.py', 'h3_build_map.py',
                              'h3_saw_deploy.py', 'h3_chunk_check.py', 'h3_saw_animations.py',
                              'h3_make_saw.py', 'port_backup.py', 'PORTING.md',
                              # steps 7 / 8: the HUD and the pickup text
                              'h3_kit.py', 'h3_saw_chud.py', 'h3_meter_art.py',
                              'h3_chud_sequence.py', 'h3_sprite_box.py', 'h3_weapon_glyph.py',
                              'h3_weapon_schematic.py', 'h3_saw_pickup_icon.py',
                              'h3_mcc_localization.py', 'h3_port_messages.py',
                              'h3_font_package.py', 'h3_font_codec.py', 'h3_font_repack.py')
H3_T, H3_S, H3_F, H3_M = h3_family(H3EK, 'halo3', ['010_jungle'], 'Halo3', 'h3',
                                   'levels/solo/010_jungle/010_jungle.scenario')
ODST_T, ODST_S, ODST_F, ODST_M = h3_family(H3ODSTEK, 'halo3odst', ['sc150'], 'Halo3ODST', 'odst',
                                           'levels/atlas/sc150/sc150.scenario')

# --- STEP 4b, the fields no card covers (port_field_audit.py, 2026-10-05) -------------
# the audit + the before/after proof in every profile; each game's writer beside it
FIELD_SCRIPTS = ('port_field_audit.py', 'kit_tag_diff.py', 'h4_weapon_diff.py',
                 'port_role_compare.py', 'port_ttk.py')
SCRIPTS += FIELD_SCRIPTS + ('saw_port_values.py', 'make_port_catalog.py')
H2_SCRIPTS += FIELD_SCRIPTS + ('h2_saw_yardstick.py', 'h2_saw_numbers.py', 'h2_tagfield.py',
                               'h2_tagfield_offsets.json', 'make_port_catalog_h2.py',
                               'h2_saw_weapon.py')
REACH_SCRIPTS += FIELD_SCRIPTS + ('reach_saw_tag_numbers.py',)
H3_SCRIPTS += FIELD_SCRIPTS + ('h3_saw_tag_numbers.py', 'make_port_catalog_h3.py',
                               'make_port_catalog_odst.py', 'balance_port.py')
H4_SCRIPTS += FIELD_SCRIPTS

# --- Halo 1 PORTS, from their configs (ports_h1/<weapon>.py; H1_PORT_PLAN.md phase 0) ----
# Every configured weapon is picked up AUTOMATICALLY: its weapon folder and sound folder
# (tags + data, from its reservations), and the shared tags its 'pickable' section edits IN
# PLACE -- each with the `<tag>.before_pickable` stock copy h1_pickable_weapons leaves beside
# it: the enemies' actor variants it changes (drops), the effects it rides on (death_drop),
# the scenarios it is made resident in (palette_levels), plus the sheets / message list /
# player animations every port shares. A config's 'backup' section adds anything else:
# {'trees': [tag-relative folders], 'shared': [tag-relative files with extension]}.
# Before 2026-10-07 these were hand lists here (sword, fuel rod, Sentinel Beam).
sys.path.insert(0, HERE)
import ports_h1  # noqa: E402

H1_SHARED_ALL = ('ui/hud/bitmaps/combined/hud_msg_icons_r.bitmap',
                 'ui/hud/bitmaps/combined/hud_reticles.bitmap',
                 'ui/hud/bitmaps/combined/hud_reticles_r.bitmap',
                 'ui/hud/hud_item_messages.unicode_string_list',
                 'characters/cyborg/cyborg.model_animations')


def h1_port_items():
    """(trees, shared) for every Halo 1 port config."""
    trees, shared = [], []
    rel = lambda t: t.replace('\\', '/')
    for _key, p in ports_h1.all_ports():
        r = p.get('reservations') or {}
        w = p.get('pickable') or {}
        extra = p.get('backup') or {}
        for d in [r.get('weapon_dir'), r.get('sound_dir')] + list(extra.get('trees', ())):
            if d:
                for root in ('tags', 'data'):
                    trees.append((os.path.join(HCEEK, root, *d.split('\\')),
                                  '%s/%s' % (root, rel(d)), True))
        files = list(extra.get('shared', ()))
        files += [x + '.actor_variant' for x in w.get('drops', {})]
        files += [x + '.effect' for x in w.get('death_drop', ())]
        for x, d in w.get('death_effect', {}).items():
            files += [x + '.effect', d['coll'] + '.model_collision_geometry']
        files += [r'levels\%s\%s.scenario' % (l, l) for l in w.get('palette_levels', ())]
        if w:
            files += [x.replace('/', '\\') for x in H1_SHARED_ALL]
        for f in files:
            for x in ('', '.before_pickable'):
                shared.append((os.path.join(HCEEK, 'tags', *f.split('\\')) + x,
                               'shared/' + rel(f) + x))
    return trees, shared


_seen = {t[0].lower() for t in TREES} | {s[0].lower() for s in SHARED}
_t, _s = h1_port_items()
for _item in _t + _s:
    if _item[0].lower() not in _seen:
        _seen.add(_item[0].lower())
        (TREES if len(_item) == 3 else SHARED).append(_item)
# a50 carried the first in-place scenario edit (the restored weapons' test placements)
for _x in ('', '.before_pickable'):
    _p = os.path.join(HCEEK, 'tags', 'levels', 'a50', 'a50.scenario') + _x
    if _p.lower() not in _seen:
        SHARED.append((_p, 'shared/levels/a50/a50.scenario' + _x))
SCRIPTS += ('h3_fp_pose.py', 'h1_fp_retarget.py', 'fp_render.py', 'h1_scaled_model.py',
            'h1_pickable_weapons.py', 'h1_rocket_meter.py', 'h3_hud_art.py',
            'h1_add_reticle.py', 'h1_hud_sheet.py', 'h1_port_sounds.py', 'h3_sprite_box.py')
SCRIPTS += ('h3_rm_to_jms.py', 'h1_h3_weapon_model.py', 'h1_enemy_test_map.py',
            'make_port_catalog_h1_restored.py', 'make_port_catalog_h1_ports.py',
            'h1_port_test_map.py', 'H1_PORT_PLAN.md')
SCRIPTS += tuple('ports_h1/' + f for f in sorted(os.listdir(os.path.join(HERE, 'ports_h1')))
                 if f.endswith('.py'))
# step 5b + staging tools, and every local module the restored-weapon tools import
# (closure checked 2026-10-06)
# the ARMED cards' firing data: the profiles (the SAW's, the Sentinel Beam's same-game
# one), the tool that writes them, and the enhancer module that reads them
FILES += [(os.path.join(TOOL, 'ai_firing_profiles.json'), 'catalog/ai_firing_profiles.json'),
          (os.path.join(TOOL, 'h1_enemy_weapons.py'), 'tool/h1_enemy_weapons.py')]
SCRIPTS += ('ai_firing_profile.py',)
SCRIPTS += ('h1_role_compare.py', 'h1_stage_balanced.py', 'fsb5_merge.py', 'h1_loosetag.py',
            'h3_anim_decode.py', 'h3_kit.py', 'install_script.py', 'paths.py', 'port_env.py',
            'saw_port_sounds.py')
# wave B (the DMR, the Reach pilot, 2026-10-10): the Reach reader every Reach-source port's
# `reach:` paths go through, the byte-identical proof tool, step 4a's source-side table
# (h3_weapon_values, now --kit reach) and step 11's carrier listing
SCRIPTS += tuple(s for s in ('reach_tags.py', 'port_sha_snapshot.py', 'h3_weapon_values.py',
                             'h1_weapon_carriers.py', 'h1_port_template_diff.py',
                             'h1_effect_particles.py', 'h1_antr_diff.py')
                 if s not in SCRIPTS and os.path.exists(os.path.join(HERE, s)))
# two ports in parallel (2026-10-12): the shared-kit lock every shared-step script imports,
# the whole-proof driver, the residency + size checks of the batch rebuilds
SCRIPTS += tuple(s for s in ('kit_lock.py', 'port_tool_proof.py', 'h1_port_residency.py',
                             'h1_size_test_map.py')
                 if s not in SCRIPTS and os.path.exists(os.path.join(HERE, s)))
# the Focus Rifle (B7, 2026-10-13): the FP muzzle offset, test beam variants, the live probe (its
# --bursts measured the 30/s rate), the H1 values / projectile responses, Reach's damage table
SCRIPTS += tuple(s for s in ('h1_fp_muzzle.py', 'h1_beam_variant.py', 'h1_weapon_state_probe.py',
                             'h1_weapon_values.py', 'h1_projectile_responses.py',
                             'reach_damage_table.py', 'reach_tag_fields.py', 'h1_role_compare.py')
                 if s not in SCRIPTS and os.path.exists(os.path.join(HERE, s)))
# wave C (Halo 4 source, C1-C5, added 2026-10-16 at the Scattershot's close-out: the list stopped at wave
# B): the `h4:` reader + Foundry FP decode / reference, Wwise + sound research, materials / stand-in maps,
# the model-buffer cap + decimation, the FP camera / hand checks, check 6, the commit / catalog-key tools of
# the parallel sessions, the supercombine count, the effect / FP-state probes
SCRIPTS += tuple(s for s in ('h4_tags.py', 'h4_fp_dump.py', 'h4_fp_jump.py', 'h4_fp_reference.py',
                             'h4_wwise.py', 'h4_sound_research.py', 'h4_cache_refs.py',
                             'h4_standin_diffuse.py', 'h4_effect_particles.py', 'h4_rm.py',
                             'h1_decimate.py', 'h1_decimate_blend.py', 'h1_decimate_render.py',
                             'h1_model_buffer.py', 'h1_box_collision.py', 'h1_gbxmodel_render.py',
                             'h1_fp_camera_render.py', 'h1_fp_hand_clip.py', 'h1_species_skill_compare.py',
                             'h1_tag_writes_proof.py', 'kit_commit.py', 'port_catalog_keys.py',
                             'port_field_audit.py', 'port_sound_refs.py', 'h1_supercombine_count.py',
                             'h1_hit_effect_load.py', 'h1_fp_state_probe.py', 'h1_projectile_probe.py',
                             'h1_melee_fire_probe.py', 'death_penalty.py',
                             # the polyart scope (C4: missing from this list until C6's re-check) and C6's
                             # read-only tools: flags by name, .material values, a scope fit overlay, the
                             # Armed player-side numbers, a source AI entry for any weapon
                             'h4_polyart.py', 'h4_polyart_scope.py', 'h4_flag_names.py',
                             'h4_material_params.py', 'h4_scope_overlay.py', 'h1_armed_player_ttk.py',
                             'ai_firing_entry.py',
                             # C8's read-only tools: a Wwise event's layers, candidate layer mixes to
                             # listen to, a Halo 4 projectile's fuse / flight / damage at a glance
                             'h4_event_layers.py', 'h4_layer_mix.py', 'h4_projectile_summary.py',
                             # C7's: the halo1.dll charge latch (its own session) and the read-only tools: an
                             # H4 tag pair diff (MP vs _pve), an AI entry over every map, a charge trigger's
                             # probe timeline, a projectile's effects / sounds, 4b by hand for a damage effect
                             'h1_charge_latch.py', 'h4_tag_pair_diff.py', 'ai_firing_search.py',
                             'h1_trigger_trace.py', 'h1_proj_effects.py', 'h1_jpt_pair_4b.py')
                 if s not in SCRIPTS and os.path.exists(os.path.join(HERE, s)))
FILES +=[(os.path.join(TOOL, 'port_sounds.py'), 'tool/port_sounds.py')] if not any(
    f[0].endswith('port_sounds.py') for f in FILES) else []

# --- Halo 2 PORTS, from their configs (ports_h2/<weapon>.py; H2_PORT_PLAN.md phase 0) -----
# Every configured weapon AUTOMATICALLY: the folders it owns (weapon, effects, sound, both
# species' FP graph folders -- tags + data), the files it owns inside shared folders (its HUD
# and the five HUD bitmaps + their TIFFs), and what every port EDITS IN PLACE: each level's
# weapons resource (+ the .before_residency copy h2_port_residency leaves) and scenario, the
# hud_messages list (tag + its .txt in every data folder), the eight fonts (already above).
# A config's 'backup' section adds {'trees': [tag-relative folders], 'extra': [absolute files]}.
import ports_h2  # noqa: E402


def h2_port_items():
    trees, shared, seen = [], [], set()
    rel = lambda t: t.replace('\\', '/')

    def tree(root, d):
        src = os.path.join(H2EK, root, *d.split('\\'))
        if src.lower() not in seen:
            seen.add(src.lower())
            trees.append((src, '%s/%s' % (root, rel(d)), True))

    taken = set()

    def one(src, dst):
        if src.lower() not in seen:
            seen.add(src.lower())
            if dst.lower() in taken:
                # two sources of one name: the second used to OVERWRITE the first, and every Halo 2 backup from 2026-10-30 to
                # 12-29 holds the pristine character graphs (E:) in place of the kit's -- it goes under its own full path
                dst = 'source/' + rel(src).replace(':', '')
            taken.add(dst.lower())
            shared.append((src, dst))

    for _key, p in ports_h2.all_ports():
        for d in ports_h2.owned_dirs(p) + list((p.get('backup') or {}).get('trees', ())):
            for root in ('tags', 'data'):
                tree(root, d)
        for f in ports_h2.owned_files(p):
            one(os.path.join(H2EK, 'tags', *f.split('\\')), 'tags/' + rel(f))
            if f.endswith('.bitmap'):
                t = os.path.splitext(f)[0] + '.tif'
                one(os.path.join(H2EK, 'data', *t.split('\\')), 'data/' + rel(t))
        for x in (p.get('backup') or {}).get('extra', ()):
            one(x, 'source/' + os.path.basename(x))
        # every other HUD file under the port's own name: owned_files knows five fixed names, and the scope masks, zoomed
        # reticles and glyph shaders of eight ports were in no backup (found 2026-12-29)
        r = p.get('reservations') or {}
        own = tuple(n.lower() for n in (r.get('hud_bitmap_prefix'), r.get('hud') and os.path.basename(
            r['hud'].replace('\\', '/')) + '_') if n)
        for root in ('tags', 'data'):
            for d, _dirs, files in os.walk(os.path.join(H2EK, root, 'ui', 'hud')) if own else ():
                for f in files:
                    if f.lower().startswith(own) and not f.lower().endswith(('.bak', '.tmp')):
                        q = os.path.join(d, f)
                        one(q, root + '/' + rel(os.path.relpath(q, os.path.join(H2EK, root))))
    for lvl in ports_h2.LEVELS:
        base = os.path.join(H2EK, 'tags', 'scenarios', 'solo', lvl)
        for f, d in ((os.path.join(base, 'resources', lvl + '.scenario_weapons_resource'),
                      'shared/scenarios/%s.scenario_weapons_resource' % lvl),
                     (os.path.join(base, lvl + '.scenario'), 'shared/scenarios/%s.scenario' % lvl)):
            one(f, d)
            if os.path.exists(f + '.before_residency'):
                one(f + '.before_residency', d + '.before_residency')
    one(os.path.join(H2EK, 'tags', 'ui', 'hud', 'hud_messages.multilingual_unicode_string_list'),
        'tags/ui/hud/hud_messages.multilingual_unicode_string_list')
    for d in sorted(glob.glob(os.path.join(H2EK, 'data*'))):
        t = os.path.join(d, 'ui', 'hud', 'hud_messages.txt')
        if os.path.exists(t):
            one(t, '%s/ui/hud/hud_messages.txt' % os.path.basename(d))
    return trees, shared


_h2t, _h2s = h2_port_items()
_seen2 = {t[0].lower() for t in H2_TREES} | {x[0].lower() for x in H2_SHARED}
H2_TREES += [t for t in _h2t if t[0].lower() not in _seen2]
H2_SHARED += [x for x in _h2s if x[0].lower() not in _seen2]
H2_SCRIPTS += tuple(s for s in (
    'H2_PORT_PLAN.md', 'kit_lock.py', 'h2_size_test_map.py', 'h2_stringid.py', 'h2_port_snapshot.py',
    'h2_weapon_state_probe.py', 'h2_armed_charge_test.py', 'h2_anchored_fill.py', 'h2_port_tool_proof.py', 'h2_tool_noise_check.py', 'h2_port_residency.py', 'h2_port_test_map.py', 'h2_rebuild_all.py',
    'h2_port_geometry.py', 'h2_port_textures.py', 'h2_port_weapon.py', 'h2_port_numbers.py',
    'h2_port_collision.py', 'h2_port_meter.py', 'h2_port_hud_plate.py', 'h2_port_reticle.py',
    'h2_port_scope.py', 'h2_port_glyph.py', 'h2_port_messages.py', 'h2_port_animations.py',
    'h2_port_sounds.py', 'saw_port_foley.py', 'saw_port_sounds.py', 'h3_weapon_glyph.py',
    'h2_port_fp_anims.py', 'h2_graph_teach.py', 'h2_armed_test.py', 'h2_ar_ttk_4a.py',
    'h2_pl_ttk_4a.py', 'h2_pl_scope_fit.py', 'h2_tag_dump.py', 'h2_role_compare.py',
    'h2_fo_ttk_4a.py', 'h2_map_poke.py', 'h2_fp_marker_pose.py', 'h2_fp_anim_seams.py', 'h2_squad_weapons.py',
    'h2_function_data.py',
    'reports/h2_plasma_launcher_reach_scope_ref.webp',
    'balance_Assault_Rifle_Halo3_to_Halo2.json')
    if s not in H2_SCRIPTS)
# wave C's Halo 2 tools the list missed (added at the Boltshot's close-out re-check, 2026-12-15): C2's zero-run
# anchor finder and 4a script, C3's bitmap colour reader, 4a script and per-mode balance table, the stand-in diffuse
H2_SCRIPTS += tuple(s for s in ('h2_field_anchor.py', 'h2_su_ttk_4a.py', 'h4_standin_diffuse.py',
                                'h2_bitmap_colors.py', 'h2_bs_ttk_4a.py', 'balance_Boltshot_Halo4_to_Halo2.json',
                                # the LightRifle (C4): its 4a script and its (empty) table
                                'h2_lr_ttk_4a.py', 'balance_LightRifle_Halo4_to_Halo2.json',
                                # its read-only checks, promoted at the close-out re-check (2026-12-17)
                                'h2_trigger_barrels.py', 'h4_wwise_tree.py', 'h2_uv_levels.py',
                                # the Scattershot (C5) and the Binary Rifle (C6): 4a scripts, tables, read-only checks
                                'h2_ss_ttk_4a.py', 'balance_Scattershot_Halo4_to_Halo2.json', 'h2_reload_probe.py',
                                'h2_decal_gap.py', 'h2_squads.py',
                                'h2_bi_ttk_4a.py', 'balance_Binary_Rifle_Halo4_to_Halo2.json', 'h2_plate_box.py',
                                # the Railgun (C7): its 4a script and its (empty) table
                                'h2_rg_ttk_4a.py', 'balance_Railgun_Halo4_to_Halo2.json', 'h2_fp_anims_proof.py',
                                # the Sticky Detonator (C8): its 4a script and its (empty) table
                                'h2_sd_ttk_4a.py', 'balance_StickyDetonator_Halo4_to_Halo2.json', 'h2_fp_hand_overlap.py',
                                # the Incineration Cannon (C9): its 4a script and its (empty) table, the effect builder,
                                # the hands measured by surface
                                'h2_ic_ttk_4a.py', 'balance_Incineration_Cannon_Halo4_to_Halo2.json',
                                'h2_effect_build.py', 'h2_fp_hand_fit.py',
                                # read-only: the glow's share of the FP view, Halo 4's emitters and lights, the scope's bands
                                'h2_fp_glow_view.py', 'h4_effect_emitters.py', 'h4_scope_bands.py')
                    if s not in H2_SCRIPTS and os.path.exists(os.path.join(HERE, s)))
H2_SCRIPTS += tuple('ports_h2/' + f for f in sorted(os.listdir(os.path.join(HERE, 'ports_h2')))
                    if f.endswith('.py'))

PROFILES = {
    'h1': {'trees': TREES, 'shared': SHARED, 'files': FILES, 'maps': MAPS,
           'scripts': SCRIPTS, 'label': 'saw-h1'},
    'h2': {'trees': H2_TREES, 'shared': H2_SHARED, 'files': H2_FILES, 'maps': [],
           'scripts': H2_SCRIPTS, 'label': 'saw-h2'},
    'h3': {'trees': H3_T, 'shared': H3_S, 'files': H3_F, 'maps': H3_M,
           'scripts': H3_SCRIPTS, 'label': 'saw-h3'},
    'odst': {'trees': ODST_T, 'shared': ODST_S, 'files': ODST_F, 'maps': ODST_M,
             'scripts': H3_SCRIPTS + ('odst_ek_build.py',), 'label': 'saw-odst'},
    'reach': {'trees': REACH_TREES, 'shared': REACH_SHARED, 'files': REACH_FILES,
              'maps': REACH_MAPS, 'scripts': REACH_SCRIPTS, 'label': 'saw-reach'},
    'h4': {'trees': H4_TREES, 'shared': H4_SHARED, 'files': H4_FILES, 'maps': H4_MAPS,
           'scripts': H4_SCRIPTS, 'label': 'focus-rifle-h4'},
}


def copy_tree(src, dst):
    n = 0
    for base, _dirs, files in os.walk(src):
        rel = os.path.relpath(base, src)
        out = os.path.join(dst, rel) if rel != '.' else dst
        os.makedirs(out, exist_ok=True)
        for f in files:
            shutil.copy2(os.path.join(base, f), os.path.join(out, f))
            n += 1
    return n


def copy_one(src, dst):
    if not os.path.exists(src):
        return 0
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    return 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--game', default='h1', choices=sorted(PROFILES))
    ap.add_argument('--label', default=None)
    ap.add_argument('--no-maps', action='store_true')
    a = ap.parse_args()
    prof = PROFILES[a.game]
    trees, shared, files = prof['trees'], prof['shared'], prof['files']
    maps, scripts = prof['maps'], prof['scripts']
    if a.label is None:
        a.label = prof['label']
    used = {}
    for src, rel in shared + files + ([] if a.no_maps else maps):
        used.setdefault(rel.replace(B, '/').lower(), []).append(src)
    clash = ['%s <- %s' % (k, ', '.join(v)) for k, v in used.items() if len({x.lower() for x in v}) > 1]
    if clash:                              # a second file of one name would silently replace the first
        raise SystemExit('two files for ONE place in the backup:\n  ' + '\n  '.join(clash))
    stamp = datetime.datetime.now().strftime('%Y-%m-%d')
    out = os.path.join(ROOT, '%s_%s' % (stamp, a.label))
    os.makedirs(out, exist_ok=True)
    total = 0
    for src, rel, _is_dir in trees:
        if os.path.isdir(src):
            n = copy_tree(src, os.path.join(out, rel.replace('/', B)))
            print('  %-34s %d file(s)' % (rel, n))
            total += n
    for src, rel in shared + files + ([] if a.no_maps else maps):
        n = copy_one(src, os.path.join(out, rel.replace('/', B)))
        print('  %-34s %s' % (rel, 'ok' if n else 'MISSING: ' + src))
        total += n
    # NAME the ones that are not there. This list is the only record of what a port's
    # tooling consists of, and for a while it quietly ran nine short: the Halo 1 tools
    # were rescued out of a session scratchpad, saw_port_values.py was missed, and the
    # build stayed broken until someone ran it. "31 of 39" reads like a number rather
    # than a loss, so a shortfall now says which files and refuses to be background.
    n, gone = 0, []
    for s in scripts:
        got = copy_one(os.path.join(HERE, s), os.path.join(out, 'scripts', s))
        n += got
        if not got:
            gone.append(s)
    print('  %-34s %d of %d script(s)' % ('scripts/', n, len(scripts)))
    if gone:
        print('  %-34s %s' % ('  NOT IN THE TOOLKIT:', ', '.join(gone)))
        print('  %-34s %s' % ('', 'the manifest names them and they do not exist -- '
                              'either rescue them or drop them from SCRIPTS'))
    total += n
    size = sum(os.path.getsize(os.path.join(b, f))
               for b, _d, fs in os.walk(out) for f in fs)
    print('\n%d file(s), %.1f MB -> %s' % (total, size / 1e6, out))
    # A cache file is the one artifact that cannot be rebuilt byte-identically, so make
    # sure it really landed rather than trusting the copy.
    for src, rel in ([] if a.no_maps else maps):
        dst = os.path.join(out, rel.replace('/', B))
        if os.path.exists(dst):
            same = filecmp.cmp(src, dst, shallow=False)
            print('verify %-28s %s' % (rel, 'identical' if same else 'MISMATCH'))


if __name__ == '__main__':
    main()
