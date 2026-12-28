#!/usr/bin/env python3
"""build.py: makes the film's scene again from the scripts in scene/.

    python3 build.py                 the film: scene/film4.blend, and scene/film4_flat.blend for rendering
    python3 build.py film2           an earlier cut (film, film2, film3)
    python3 build.py wire clay fog   the layers of the breakdown video (wire, clay, mat, night, fog, raw)

Only what is missing or older than its scripts is built again, so after changing a script just run it again.
Needs Blender 5.2 or newer. If it isn't found:  BLENDER=/path/to/blender python3 build.py
"""
import glob, os, shutil, subprocess, sys, time

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scene')

# name: (file it makes, what it needs first, Blender arguments, scripts and pictures it reads)
JOBS = {
    'cabin':  ('a7.blend', [], ['-P', 'scene.py'], ['scene.py', 'person.blend', '../car/Peykan.blend']),
    'road':   ('r2_base.blend', [], ['-P', 'scene_road.py'], ['scene_road.py', 'person.blend', '../car/Peykan.blend']),
    'people': ('people.blend', ['cabin'], ['-P', 'bake_people.py'], ['bake_people.py']),
    'film':   ('film.blend', ['road', 'people'], ['-P', 'film.py'], ['film.py', 'paper.png']),
    'film2':  ('film2.blend', ['road', 'people'], ['-P', 'film2.py'], ['film2.py', 'paper.png']),
    'film3':  ('film3.blend', ['road', 'people'], ['-P', 'film3.py'], ['film3.py', 'film2.py', 'f3_*.py', 'tx/*.png']),
    'scene':  ('film4.blend', ['road', 'people'], ['-P', 'film4.py'], ['film4.py', 'film2.py', 'film3.py', 'f3_cabin.py', 'f3_south.py', 'f3_north.py', 'f4_*.py', 'f4_expo.txt', 'tx/*.png']),
    'film4':  ('film4_flat.blend', ['scene'], ['-P', 'flatten.py', '--', 'film4.blend', 'film4_flat.blend', 'twin 0=Peykan | Move car'], ['flatten.py']),
    'grey':   ('rough4.blend', ['film4'], ['-P', 'rough4.py', '--', 'film4_flat.blend', 'rough4.blend'], ['rough4.py']),
    'wire':   ('wire.blend', ['grey'], ['rough4.blend', '-P', 'bd_wire.py', '--', 'wire.blend', '1.15', 'apply'], ['bd_wire.py']),
    'clay':   ('clay.blend', ['grey'], ['rough4.blend', '-P', 'bd_clay.py', '--', 'clay.blend'], ['bd_clay.py']),
}
for k in ('mat', 'night', 'fog', 'raw'):
    JOBS[k] = (k + '.blend', ['film4'], ['film4_flat.blend', '-P', 'bd_layer.py', '--', k + '.blend', k], ['bd_layer.py'])


def blender():
    places = [os.environ.get('BLENDER'), shutil.which('blender'), '/Applications/Blender.app/Contents/MacOS/Blender']
    places += sorted(glob.glob(r'C:\Program Files\Blender Foundation\Blender *\blender.exe'), reverse=True)
    for p in places:
        if p and os.path.exists(p):
            return p
    sys.exit('Blender not found. Say where it is:  BLENDER=/path/to/blender python3 build.py')


def make(name, done):
    if name in done:
        return
    out, needs, args, reads = JOBS[name]
    for n in needs:
        make(n, done)
    done.add(name)
    path = lambda f: os.path.join(HERE, f)
    sources = [f for r in reads for f in glob.glob(path(r))] + [path(JOBS[n][0]) for n in needs]
    if os.path.exists(path(out)) and all(os.path.getmtime(f) <= os.path.getmtime(path(out)) for f in sources):
        return print('%-18s already there' % out)
    t = time.time()
    print('%-18s ...' % out, end='', flush=True)
    r = subprocess.run([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1', *args], cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
    if r.returncode or not os.path.exists(path(out)):
        print(' failed\n\n' + r.stdout[-3000:])
        sys.exit(1)
    print(' %.0f s, %.0f MB' % (time.time() - t, os.path.getsize(path(out)) / 1e6))


if __name__ == '__main__':
    want = sys.argv[1:] or ['film4']
    if any(w not in JOBS for w in want):
        sys.exit(__doc__)
    BLENDER = blender()
    done = set()
    for w in want:
        make(w, done)
