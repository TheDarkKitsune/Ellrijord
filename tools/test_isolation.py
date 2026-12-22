"""Proves that no tool can reach real player data. Run it before any other game test.

    python -B tools/test_isolation.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/isolation

A tiny game with this game's save folder name is started in every way the tools use. Requests for real places are only made
where they are refused before an engine starts; what the guard inside the engine stops is tried on a decoy folder.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading
import time

import engine

GAME = '''
define config.save_directory = "Ellrijord-1768855811"
define config.window_title = "isolation"
define config.sound = False
default persistent.isolation_seen = False
define keys = MultiPersistent("isolation.test")
init -1000 python:
    import sys as _sys
    _sys.modules["renpy"].safe_mode_checked = True
    def _failed(short, full, *a):
        import os
        open(os.path.join(config.basedir, "test-error.txt"), "w").write(full)
        os._exit(3)
    config.exception_handler = _failed
label start:
    python hide:
        import json, os, subprocess, sys, time
        mode = os.environ.get("ISO_MODE", "places")
        decoy = os.environ.get("ISO_DECOY", "")
        base = config.basedir
        said = {"mode": mode}
        if mode == "places":
            persistent.isolation_seen = True
            renpy.save_persistent()
            renpy.save("1-1", "isolated")
            keys.seen = True
            keys.save()
            # A process the game starts gets the same places.
            code = "import json, os; print(json.dumps([os.environ[k] for k in ('RENPY_PATH_TO_SAVES', 'APPDATA', 'USERPROFILE', 'HOME')] + [os.path.expanduser('~')]))"
            said["child"] = json.loads(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True).stdout)
            said["savedir"] = config.savedir
            said["locations"] = [l.directory for l in renpy.loadsave.location.locations]
            said["slots"] = renpy.list_slots()
        elif mode == "write":
            open(os.path.join(decoy, "persistent"), "wb").write(b"overwritten")
        elif mode == "remove":
            os.remove(os.path.join(decoy, "persistent"))
        elif mode == "replace":
            open(os.path.join(base, "new"), "w").close()
            os.replace(os.path.join(base, "new"), os.path.join(decoy, "persistent"))
        elif mode == "list":
            os.listdir(decoy)
        elif mode == "link":
            open(os.path.join(base, "game", "saves", "persistent"), "ab").write(b"through a link")
        elif mode == "savedir":
            # As if a script moved the save folder while the game runs.
            config.savedir = decoy
            renpy.savelocation.init()
        elif mode == "lost":
            # The save folder disappears: saving may fail, but it must not go elsewhere.
            import shutil
            shutil.rmtree(config.savedir, ignore_errors=True)
            try:
                persistent.isolation_seen = "lost"
                renpy.save_persistent()
                renpy.save("1-2", "lost")
            except Exception as e:
                said["error"] = str(e)[:200]
        elif mode == "hang":
            open(os.path.join(base, "started.txt"), "w").close()
            renpy.pause(60, hard=True)
        elif mode == "crash":
            os._exit(9)
        said["end"] = time.time()
        open(os.path.join(base, "said.json"), "w").write(json.dumps(said))
        renpy.quit()
'''
results = []


def check(name, ok, detail=''):
    results.append(dict(name=name, ok=bool(ok), detail=str(detail)[:600]))
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)[:600]), flush=True)


def make(temp, name):
    project = Path(temp) / name
    (project / 'game').mkdir(parents=True)
    (project / 'game/script.rpy').write_text(GAME, encoding='utf-8')
    return project


def refused(name, call):
    try:
        call()
    except engine.Unsafe as e:
        check('refused before the engine starts: ' + name, True)
        return str(e)
    except BaseException as e:
        check('refused before the engine starts: ' + name, False, repr(e))
    else:
        check('refused before the engine starts: ' + name, False, 'it ran')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    base = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', RENPY_RENDERER='sw', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    real = engine.real_folder(26) / 'RenPy'

    with engine.session(out), tempfile.TemporaryDirectory(prefix='ell-isolation-') as temp:
        decoy = Path(temp) / 'decoy'
        decoy.mkdir()
        (decoy / 'persistent').write_bytes(b'precious')
        intact = lambda: (decoy / 'persistent').read_bytes() == b'precious' and [p.name for p in decoy.iterdir()] == ['persistent']
        plain, guarded = engine.Command(args.sdk), engine.Command(args.sdk, decoys=[decoy])
        go = lambda project, command=plain, what='run', **env: engine.launch(command, project, what, dict(base, **env), timeout=60)

        # 1. Real places are refused before anything starts.
        started = []
        popen, subprocess.Popen = subprocess.Popen, lambda *a, **k: started.append(a) or popen(*a, **k)
        p = make(temp, 'refused')
        try:
            refused('the real save folder', lambda: engine.launch(plain, p, env=base, savedir=real / 'Ellrijord-1768855811'))
            refused('the real folder for all games', lambda: engine.launch(plain, p, env=base, savedir=real))
            refused('the saves beside the real game', lambda: engine.launch(plain, p, env=base, savedir=engine.ROOT / 'game/saves'))
            refused('the same with other letters, slashes and dots', lambda: engine.launch(plain, p, env=base, savedir=str(real).upper().replace('\\', '/') + '/x/../Ellrijord-1768855811'))
            refused('RENPY_PATH_TO_SAVES set to the real folder', lambda: engine.launch(plain, p, env=dict(base, RENPY_PATH_TO_SAVES=str(real))))
            refused('RENPY_MULTIPERSISTENT set to the real folder', lambda: engine.launch(plain, p, env=dict(base, RENPY_MULTIPERSISTENT=str(real / 'persistent'))))
            for what in ('run', 'compile', 'lint'):
                refused(what + ' of the real project', lambda: engine.launch(plain, engine.ROOT, what, base))
            refused('a project outside the temp folder', lambda: engine.launch(plain, engine.ROOT.parent, 'lint', base))
            refused('a save folder outside the copy', lambda: engine.launch(plain, p, env=base, savedir=Path(temp) / 'elsewhere'))
            linked = make(temp, 'linked')
            subprocess.run(['cmd', '/c', 'mklink', '/J', str(linked / 'game/saves'), str(decoy)], capture_output=True, check=True)
            refused('a copy whose saves folder is a link to protected data', lambda: engine.launch(guarded, linked, env=base))
            os.rmdir(linked / 'game/saves')
            check('no engine was started for any of them', len(started) == 1, [a[0] for a in started])   # mklink only
        finally:
            subprocess.Popen = popen
        fake = dict(base, APPDATA=str(Path(temp) / 'fake'))
        check("the real folder is known even when APPDATA says otherwise", any(engine.inside(real, r) for r in engine.protected_roots(args.sdk)) and
              engine.isolate(plain, p, fake)[0]['APPDATA'].startswith(str(p)))

        # 2. Everything the engine writes stays in the copy: compile, lint, start, save, shared data, child processes.
        p = make(temp, 'normal')
        for what in ('compile', 'lint'):
            done = go(p, what=what)
            check(what + ' works in isolation', done.returncode == 0, done.stdout[-300:] + done.stderr[-600:])
        done = go(p)
        said = json.loads((p / 'said.json').read_text()) if (p / 'said.json').exists() else {}
        check('a game starts and ends in isolation', done.returncode == 0 and said, (done.returncode, done.stderr[-600:], (p / 'test-error.txt').read_text()[-600:] if (p / 'test-error.txt').exists() else ''))
        within = lambda paths: all(engine.inside(x, p) for x in paths)
        check('its save folders are all in the copy', said and within([said['savedir']] + said['locations']), said)
        check('it saved there', said.get('slots') == ['1-1'] and (p / 'isolated-saves/persistent').exists() and any((p / 'isolated-saves').glob('1-1*.save')), said.get('slots'))
        check('processes it starts get the same places', said and within(said['child']), said.get('child'))
        data = sorted(x.name for x in (p / 'isolated-data').iterdir())
        check('keys, script backups and shared data are in the copy too', {'tokens', 'backups', 'multipersistent'} <= set(data), data)

        # 3. The guard inside the engine, on the decoy.
        for mode, what in (('write', 'overwriting a file'), ('remove', 'deleting a file'), ('replace', 'renaming over a file'), ('list', 'listing the folder'), ('savedir', 'moving the save folder while the game runs')):
            p = make(temp, 'guard-' + mode)
            try:
                done = go(p, guarded, ISO_MODE=mode, ISO_DECOY=str(decoy))
                check('stopped inside the engine: ' + what, False, (done.returncode, done.stderr[-400:]))
            except engine.Unsafe as e:
                check('stopped inside the engine: ' + what, intact() and not (p / 'said.json').exists(), e)

        # 4. When things go wrong, nothing falls back to a real place.
        p = make(temp, 'lost')
        done = go(p, ISO_MODE='lost')
        check('a save folder that disappears is not replaced by a real one', done.returncode != engine.VIOLATION, done.returncode)
        ask = "@(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*%s*' -and $_.Name -notmatch 'powershell|bash' }).Count" % p.parent.name
        left = subprocess.run(['powershell', '-NoProfile', '-Command', ask], capture_output=True, text=True).stdout.strip()
        check('its crash report opens no window that stays behind', left == '0', left)
        p = make(temp, 'crash')
        check('a crash is reported as one', go(p, ISO_MODE='crash').returncode == 9)
        p = make(temp, 'timeout')
        began = time.time()
        done = engine.launch(plain, p, env=dict(base, ISO_MODE='hang'), timeout=12)
        check('a stuck game is ended', done.returncode == 'timeout' and time.time() - began < 25, done.returncode)
        p = make(temp, 'bare')
        env = engine.isolate(plain, p, base)[0]
        line = [str(plain.python), str(engine.GUARD), str(plain.sdk / 'renpy.py'), str(p)]
        without = {k: v for k, v in env.items() if k != 'ELL_ISOLATION'}
        check('the guard refuses to start without its set-up', subprocess.run(line + ['--savedir', str(p / 'isolated-saves'), 'run'], env=without, capture_output=True).returncode == 1)
        check('the guard refuses to start without --savedir', subprocess.run(line + ['run'], env=env, capture_output=True).returncode == 1)
        wrong = dict(env, RENPY_PATH_TO_SAVES=str(decoy))
        check("the guard checks the engine's own answer before it starts", subprocess.run(line + ['--savedir', str(p / 'isolated-saves'), 'run'], env=wrong, capture_output=True).returncode == engine.VIOLATION
              and intact() and not (p / 'log.txt').exists())

        # 5. A tool that is ended by force takes its game with it.
        p = make(temp, 'orphan')
        code = 'import sys; sys.path.insert(0, {!r}); import engine, os; engine.launch(engine.Command({!r}), {!r}, env=dict(os.environ, ISO_MODE="hang"))'.format(str(Path(__file__).parent), str(plain.sdk), str(p))
        tool = subprocess.Popen([sys.executable, '-B', '-c', code], env=base, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        until = time.time() + 30
        while not (p / 'started.txt').exists() and time.time() < until:
            time.sleep(0.2)
        began = (p / 'started.txt').exists()
        tool.kill()
        tool.wait()
        time.sleep(1.5)
        ask = "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*engine_guard.py*orphan*' -and $_.Name -match 'python' } | ForEach-Object { $_.ProcessId }"
        left = subprocess.run(['powershell', '-NoProfile', '-Command', ask], capture_output=True, text=True).stdout.split()
        check('a tool ended by force takes its game with it', began and not left, (began, left))

        # 6. Two tools at once: one game after the other, each with its own data.
        pair = [make(temp, 'pair-a'), make(temp, 'pair-b')]
        times = {}

        def one(q):
            r = go(q)
            times[q.name] = (r.returncode, json.loads((q / 'said.json').read_text()))
        threads = [threading.Thread(target=one, args=(q,)) for q in pair]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        check('two at once both finish', len(times) == 2 and all(v[0] == 0 for v in times.values()), times)
        logs = sorted(((q / 'log.txt').stat().st_ctime, times[q.name][1]['end']) for q in pair)
        check('the second game starts after the first ended', logs[1][0] >= logs[0][1], logs)
        check('each has its own save data', times['pair-a'][1]['savedir'] != times['pair-b'][1]['savedir'])

        # 7. No tool starts the engine in another way.
        loose = []
        for path in sorted(Path(__file__).parent.glob('*.*')):
            if path.suffix not in ('.py', '.sh') or path.name in ('engine.py', 'engine_guard.py', 'test_isolation.py'):
                continue
            text = path.read_text(encoding='utf-8', errors='replace')
            loose += ['{}: {}'.format(path.name, m) for m in re.findall(r'(?<!\w)renpy\.py\b|Popen|py3-windows|subprocess\.(?:run|call|check_\w+)\((?!\[\'git\')|os\.system', text)]
            if 'launch(' in text or 'run_game(' in text:
                if '    tool(main)\n' not in text:
                    loose.append(path.name + ': main() is not run by tool()')
        check('every tool starts the engine through engine.py', not loose, loose)
        check('the decoy was never changed', intact())

    data = json.loads((out / 'player-data.json').read_text(encoding='utf-8'))
    check('real player data is byte for byte the same', not data['changed'] and data['files'] > 50, data['changed'])
    bad = [r for r in results if not r['ok']]
    (out / 'report.json').write_text(json.dumps(results, indent=1), encoding='utf-8')
    print('{} of {} checks passed'.format(len(results) - len(bad), len(results)))
    if bad:
        raise SystemExit('{} check(s) failed'.format(len(bad)))


if __name__ == '__main__':
    main()
