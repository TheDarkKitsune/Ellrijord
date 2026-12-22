"""Starts Ren'Py for engine.py, inside the engine's own Python. Not for use by hand.

Checks, with the engine's own rule and in the engine's own environment, where its data will go, then watches every file
the process opens, lists, makes, renames or removes. The first one in real player data ends the process with code 97.
"""
import json
import os
import runpy
import sys
import types

setup = os.environ.get('ELL_ISOLATION')
if not setup:
    sys.exit('engine_guard.py: no isolation set up. Use engine.launch().')
setup = json.loads(setup)
norm = lambda p: os.path.normcase(os.path.abspath(p))
PROTECTED = [norm(p) for p in setup['protected']]
PROJECT = norm(setup['project'])


def under(path, root):
    return path == root or path.startswith(root.rstrip('\\/') + os.sep)


def stop(what, path):
    text = 'STOPPED: {} would touch real player data: {}\n'.format(what, path)
    # Written with the low-level calls, because this can run inside any file operation.
    for fd in (os.open(os.path.join(PROJECT, 'isolation-violation.txt'), os.O_WRONLY | os.O_CREAT | os.O_APPEND), 2):
        try:
            os.write(fd, text.encode('utf-8', 'replace'))
        except OSError:
            pass
    os._exit(97)


# Event -> how many of its first arguments are paths.
EVENTS = {'open': 1, 'os.listdir': 1, 'os.scandir': 1, 'os.mkdir': 1, 'os.rmdir': 1, 'os.remove': 1, 'os.rename': 2, 'os.link': 2, 'os.symlink': 2, 'os.truncate': 1,
          'os.utime': 1, 'os.chmod': 1, 'os.startfile': 1, 'shutil.copyfile': 2, 'shutil.copytree': 2, 'shutil.move': 2, 'shutil.rmtree': 1, 'shutil.make_archive': 1,
          'sqlite3.connect': 1, '_winapi.CreateFile': 1}
busy = False


def watch(event, args):
    global busy
    count = EVENTS.get(event)
    if not count or busy:
        return
    busy = True
    try:
        for path in args[:count]:
            if isinstance(path, bytes):
                path = os.fsdecode(path)
            if not isinstance(path, (str, os.PathLike)):
                continue
            plain = norm(path)
            writes = event != 'open' or (isinstance(args[1], str) and any(c in args[1] for c in 'wax+')) or (args[1] is None and bool(args[2] & 3))
            # Following links costs a system call, so it is done where harm could be done and for anything called like a save.
            real = norm(os.path.realpath(path)) if writes or 'save' in plain or 'persistent' in plain else plain
            for root in PROTECTED:
                if under(plain, root) or under(real, root):
                    stop(event, path)
    finally:
        busy = False


def resolved():
    """Where the engine's own path_to_saves() puts saves, keys and backups, in this environment."""
    script = sys.argv[1]
    module = types.ModuleType('renpy')
    module.android = module.ios = module.macintosh = False
    module.windows = True
    module.config = types.SimpleNamespace(renpy_base=os.path.dirname(os.path.abspath(script)))
    rules = runpy.run_path(script, run_name='engine_rules')
    sys.modules['renpy'] = module
    try:
        found = [rules['path_to_saves'](os.path.join(PROJECT, 'game'), name) for name in ('Ellrijord-1768855811', 'tokens', 'backups')]
    finally:
        del sys.modules['renpy']
    return found + [setup['savedir'], os.path.join(PROJECT, 'game', 'saves'), os.environ['RENPY_MULTIPERSISTENT'], os.path.expanduser('~/RenPy'), os.path.join(os.environ['APPDATA'], 'RenPy')]


if '--savedir' not in sys.argv or norm(sys.argv[sys.argv.index('--savedir') + 1]) != norm(setup['savedir']):
    sys.exit('engine_guard.py: --savedir is missing or not the isolated one.')
for place in resolved():
    place = norm(os.path.realpath(place))
    if not under(place, norm(os.path.realpath(PROJECT))) or any(under(place, r) for r in PROTECTED):
        stop('starting the engine', place)

# After a crash Ren'Py opens its report in the user's text editor. A hidden test must not put a window on their desktop, and
# that window would outlive the run.
os.startfile = lambda *_a, **_k: None
os.environ.pop('RENPY_EDIT_PY', None)

sys.addaudithook(watch)
sys.argv = sys.argv[1:]
sys.path[0] = os.path.dirname(os.path.abspath(sys.argv[0]))
runpy.run_path(sys.argv[0], run_name='__main__')
