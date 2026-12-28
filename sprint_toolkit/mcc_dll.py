r"""Where MCC's game dlls are, for the dll-patch modules (review R2b, C1).

next_map_prefetch, h3_dll_patch, h2_dll_patch and odst_dll_patch each carried the default
Steam path, so with MCC in another library Disable Pre-Loading changed no file and said
nothing -- or patched a second MCC left at the default path.

The order is dll_tunables.find_dll's: HALO_MCC_ROOT (the enhancer hands its MCC folder
over in it), the tool's own parent, the default Steam folder. One difference: when
HALO_MCC_ROOT is an MCC folder, it is the only one looked at -- a game that is not
installed there is not installed, whatever another MCC holds. Looked up at every call,
because the folder can be changed while the enhancer runs.
"""
import os

DEFAULT = r'C:\Program Files (x86)\Steam\steamapps\common\Halo The Master Chief Collection'
GAME_DIRS = ('halo1', 'halo2', 'halo3', 'halo3odst', 'haloreach', 'halo4')


def is_mcc(root):
    """An MCC folder: any game's folder with that game's dll in it."""
    return any(os.path.isfile(os.path.join(root, g, g + '.dll')) for g in GAME_DIRS)


def find_dll(game_dir, name=None):
    """The path of <MCC>/<game_dir>/<name> (name: the folder's own by default). The path
    may not exist: that game is not installed."""
    name = name or game_dir + '.dll'
    given = os.environ.get('HALO_MCC_ROOT')
    here = os.path.dirname(os.path.abspath(__file__))
    roots = [r for r in (given, os.path.join(here, '..', '..'), DEFAULT) if r]
    cands = [os.path.normpath(os.path.join(r, game_dir, name)) for r in roots]
    if given and is_mcc(given):
        return cands[0]
    return next((c for c in cands if os.path.isfile(c)), cands[0])
