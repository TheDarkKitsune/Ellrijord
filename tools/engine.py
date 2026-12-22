"""The only way the tools start Ren'Py. Every run works on a throwaway copy, with throwaway save data.

--savedir alone is not enough: the engine also keeps script backups, save-signing keys and shared persistent data under
%APPDATA%/RenPy, and merges what it finds in <game>/saves. So launch()

- accepts only a project inside the temp folder, and never this repository;
- points --savedir, RENPY_PATH_TO_SAVES, RENPY_MULTIPERSISTENT, APPDATA, USERPROFILE and HOME into that project. Child
  processes inherit them;
- resolves every one of those places (links included) and raises Unsafe when one is, or is inside, real player data;
- starts engine_guard.py instead of renpy.py. It works out the save folders with the engine's own rule before the engine
  starts, and stops the process (exit 97) if anything in it then tries to open, list or change real player data;
- runs one game at a time on this computer (a lock that Windows releases if a tool dies), and ends the game with the tool.

    engine.tool(main)   runs a tool's main() in a session: the real player data is hashed before and after, and the tool fails
                        if it changed. It does not start while the real game is open.
"""
from contextlib import contextmanager
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
GUARD = Path(__file__).resolve().with_name('engine_guard.py')
VIOLATION = 97
REDIRECTS = ('RENPY_PATH_TO_SAVES', 'RENPY_MULTIPERSISTENT', 'APPDATA', 'USERPROFILE', 'HOME')


class Unsafe(RuntimeError):
    """The run could have reached real player data, so it was not started."""


def real_folder(csidl):
    """A Windows folder from the system itself, whatever the environment says."""
    buffer = ctypes.create_unicode_buffer(260)
    ctypes.windll.shell32.SHGetFolderPathW(None, csidl, None, 0, buffer)
    return Path(buffer.value)


def protected_roots(sdk=None):
    """Every place where real player data is, or where the engine could put it."""
    roaming, local, home = real_folder(26), real_folder(28), real_folder(40)
    roots = [roaming / 'RenPy', home / 'RenPy', ROOT / 'game/saves', ROOT.parent / (ROOT.name + '_backups')]
    if os.environ.get('APPDATA'):
        roots.append(Path(os.environ['APPDATA']) / 'RenPy')
    if os.environ.get('RENPY_PATH_TO_SAVES'):
        roots.append(Path(os.environ['RENPY_PATH_TO_SAVES']))
    # A packaged app can be given its own copy of AppData.
    roots += (local / 'Packages').glob('*/LocalCache/Roaming/RenPy')
    # The engine prefers a folder of this name in any folder above it.
    if sdk:
        roots += [p / "Ren'Py Data" for p in [Path(sdk).resolve(), *Path(sdk).resolve().parents]]
    return sorted({Path(os.path.realpath(r)) for r in roots} | {Path(os.path.abspath(r)) for r in roots})


def inside(path, root):
    a, b = os.path.normcase(os.path.realpath(path)), os.path.normcase(os.path.realpath(root))
    return a == b or a.startswith(b.rstrip('\\/') + os.sep)


class Command:
    """Which SDK to start. `decoys` are extra folders to protect, for the tests of this file."""
    def __init__(self, sdk, decoys=()):
        self.sdk = Path(sdk).resolve()
        self.decoys = [Path(d) for d in decoys]
        self.python = self.sdk / 'lib/py3-windows-x86_64/python.exe'
        if not self.python.exists():
            raise SystemExit("No Ren'Py in " + str(self.sdk))

    def protected(self):
        return protected_roots(self.sdk) + self.decoys


def isolate(command, project, env=None, savedir=None):
    """(environment, save folder, protected folders) for one run, or Unsafe."""
    project = Path(project)
    protected = command.protected()
    env = dict(os.environ if env is None else env)
    for name in ('RENPY_PATH_TO_SAVES', 'RENPY_MULTIPERSISTENT', 'RENPY_SEARCHPATH'):
        for place in env.get(name, '').split('::'):
            if place and any(inside(place, r) or inside(r, place) for r in protected):
                raise Unsafe('{} asks for real player data: {}'.format(name, place))
        env.pop(name, None)
    temp = tempfile.gettempdir()
    if inside(project, ROOT) or inside(ROOT, project) or not inside(project, temp):
        raise Unsafe('Not a throwaway copy: {}'.format(project))
    if not (project / 'game').is_dir():
        raise Unsafe('No game folder in {}'.format(project))
    savedir = Path(savedir) if savedir else project / 'isolated-saves'
    data, home = project / 'isolated-data', project / 'isolated-home'
    places = dict(RENPY_PATH_TO_SAVES=data, RENPY_MULTIPERSISTENT=data / 'multipersistent', APPDATA=home / 'AppData/Roaming', USERPROFILE=home, HOME=home)
    for name, place in [('the save folder', savedir), ('the save folder beside the game', project / 'game/saves'), *places.items()]:
        for root in protected:
            if inside(place, root) or inside(root, place):
                raise Unsafe('{} would be real player data: {}'.format(name, place))
        if not inside(place, project):
            raise Unsafe('{} is outside the throwaway copy: {}'.format(name, place))
    for place in places.values():
        place.mkdir(parents=True, exist_ok=True)
    env.update({name: str(place) for name, place in places.items()})
    env['ELL_ISOLATION'] = json.dumps(dict(project=str(project.resolve()), savedir=str(savedir.resolve()), protected=[str(p) for p in protected]))
    return env, savedir, protected


@contextmanager
def one_at_a_time(wait=5400):
    """Held while a game runs, by any tool on this computer."""
    import msvcrt
    with open(Path(tempfile.gettempdir()) / 'ellrijord-engine.lock', 'a+b') as f:
        until = time.time() + wait
        while True:
            try:
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                if time.time() > until:
                    raise SystemExit('Another tool has been running a game for too long.')
                time.sleep(0.2)
        try:
            yield
        finally:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


def _end_with_this_tool(process):
    """Windows ends the game when this tool ends, however it ends."""
    from ctypes import wintypes

    class Basic(ctypes.Structure):
        _fields_ = [('a', ctypes.c_int64), ('b', ctypes.c_int64), ('flags', wintypes.DWORD), ('c', ctypes.c_size_t), ('d', ctypes.c_size_t),
                    ('e', wintypes.DWORD), ('f', ctypes.c_size_t), ('g', wintypes.DWORD), ('h', wintypes.DWORD)]

    class Extended(ctypes.Structure):
        _fields_ = [('basic', Basic), ('io', ctypes.c_uint64 * 6), ('m', ctypes.c_size_t * 4)]
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.CreateJobObjectW.restype = wintypes.HANDLE
    k.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    k.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    job = k.CreateJobObjectW(None, None)
    info = Extended()
    info.basic.flags = 0x2000   # end every process in it when its last handle closes
    if not k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)) or not k.AssignProcessToJobObject(job, int(process._handle)):
        process.kill()
        raise OSError(ctypes.get_last_error(), 'could not tie the game to this tool')
    return job


def _hide_windows(process):
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    kind = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def visit(window, unused):
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(window, ctypes.byref(owner))
        if owner.value == process.pid:
            user32.ShowWindow(window, 0)
        return True
    callback = kind(visit)
    while process.poll() is None:
        user32.EnumWindows(callback, 0)
        time.sleep(0.1)


def launch(command, project, what='run', env=None, timeout=150, savedir=None, arguments=()):
    """Runs one engine command ('run', 'compile', 'lint') on a throwaway project, hidden. The exit code is 'timeout' when it
    had to be stopped. Raises Unsafe, before or after, when real player data was in reach."""
    env, savedir, _protected = isolate(command, project, env, savedir)
    line = [str(command.python), str(GUARD), str(command.sdk / 'renpy.py'), str(project), '--savedir', str(savedir), what, *map(str, arguments)]
    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = 0
    with one_at_a_time():
        process = subprocess.Popen(line, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace',
                                   startupinfo=info, creationflags=subprocess.CREATE_NO_WINDOW)
        job = _end_with_this_tool(process)
        threading.Thread(target=_hide_windows, args=(process,), daemon=True).start()
        code = None
        try:
            stdout, stderr = process.communicate(timeout=timeout)
            code = process.returncode
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = process.communicate()
            code = 'timeout'
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(job))
    if code == VIOLATION or (Path(project) / 'isolation-violation.txt').exists():
        raise Unsafe('The game was stopped:\n' + stderr[-1500:])
    return subprocess.CompletedProcess(line, code, stdout, stderr)


# ---------------------------------------------------------------- the copy

def snapshot(source, target):
    """Copies a game folder without its saves, caches and compiled files."""
    for path in Path(source).rglob('*'):
        relative = path.relative_to(source)
        if any(p in {'cache', 'saves', '__pycache__'} for p in relative.parts):
            continue
        if path.suffix in {'.rpyc', '.rpymc', '.bak', '.old', '.new', '.pyc', '.pyo'}:
            continue
        dest = target / relative
        if path.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if path.suffix in {'.rpy', '.rpym', '.py'}:
                shutil.copy2(path, dest)
            else:
                try:
                    os.link(path, dest)
                except OSError:
                    shutil.copy2(path, dest)
    # Holding Shift while a game starts opens the engine's safe-mode menu, which nobody is here to answer. Someone typing or
    # playing on this computer at that moment is enough, so the copy doesn't look.
    (target / 'zz_test_no_safe_mode.rpy').write_text(
        "init -999 python:\n    import sys as _test_sys\n    _test_sys.modules['renpy'].safe_mode_checked = True\n", encoding='utf-8')


# ---------------------------------------------------------------- proof that the real data did not change

def player_data():
    """{file: [SHA-256, size, modified]} of the real player data of this game."""
    app = real_folder(26) / 'RenPy'
    name = re.search(r'define config\.save_directory = "([^"]+)"', (ROOT / 'game/options.rpy').read_text(encoding='utf-8-sig')).group(1)
    files = {}
    for root in (app / name, app / 'persistent', app / 'tokens', ROOT / 'game/saves'):
        for p in sorted(root.rglob('*')) if root.is_dir() else [root] if root.exists() else []:
            stat = p.stat()
            # A folder is listed too, so that one that appears or goes is noticed.
            files[str(p)] = [hashlib.sha256(p.read_bytes()).hexdigest(), stat.st_size, stat.st_mtime_ns] if p.is_file() else 'folder'
    # The engine's script backups are not player data, but tests must not add to them either.
    backups = app / 'backups'
    files['script backups'] = sorted(p.name for p in backups.iterdir()) if backups.exists() else []
    return files


def real_game_running():
    """Command lines of real copies of this game that are open now."""
    ask = "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|renpy|ellrijord' } | ForEach-Object { $_.CommandLine }"
    lines = subprocess.run(['powershell', '-NoProfile', '-Command', ask], capture_output=True, text=True, errors='replace').stdout.splitlines()
    root = os.path.normcase(str(ROOT))
    plain = lambda text: os.path.normcase(text.replace('/', '\\'))
    return [l for l in lines if l.strip() and 'engine_guard.py' not in l and
            (re.search(r'ellrijord[^\\/"]*\.exe', l, re.I) or ('renpy' in l.lower() and re.search(re.escape(root) + r'(?![\w\\-])', plain(l)) and '\\tools\\' not in plain(l)))]


def changes(before, after):
    return sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))


@contextmanager
def session(out):
    """Around a whole tool: refuses to start while the real game is open, and proves that the real data stayed as it was."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if real_game_running():
        raise SystemExit('Ellrijord is open. Close it first, so that its data can be compared before and after the tests.')
    before, began = player_data(), time.strftime('%Y-%m-%d %H:%M:%S')
    try:
        yield
    finally:
        after = player_data()
        changed = changes(before, after)
        count = sum(isinstance(v, list) and k != 'script backups' for k, v in after.items())
        (out / 'player-data.json').write_text(json.dumps(dict(began=began, ended=time.strftime('%Y-%m-%d %H:%M:%S'), files=count, changed=changed, before=before, after=after), indent=1), encoding='utf-8')
        if changed:
            print('REAL PLAYER DATA CHANGED DURING THIS RUN:\n  ' + '\n  '.join(changed), flush=True)
            raise Unsafe('Real player data changed during this run. See player-data.json. (If the game was being played, that is why.)')
        print('real player data: {} files, unchanged byte for byte'.format(count), flush=True)


def tool(main):
    """Runs a tool's main() in a session. The proof goes to its --output folder."""
    if '--list' in sys.argv or '-h' in sys.argv or '--help' in sys.argv:
        return main()
    out = sys.argv[sys.argv.index('--output') + 1] if '--output' in sys.argv[:-1] else None
    if out:
        with session(out):
            main()
    else:
        with tempfile.TemporaryDirectory(prefix='ell-proof-') as temp, session(temp):
            main()
