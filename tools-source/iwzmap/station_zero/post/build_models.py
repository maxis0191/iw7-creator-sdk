"""One command for the Capsule Post models (package CP2).

    python -B build_models.py <out_root> [--copy copy.json] [--renders] [--only name,name]

<out_root>/art       textures (make_post_art.py)
<out_root>/authored  .glb + .materials.json per model, anchors.json, stats.json (post_models.py in headless Blender)
<out_root>/renders   one Blender render per model (--renders)
<out_root>/port      the dump root Studio can use: settings.build.kit.dumps = {"post": ["<out_root>/port"]} and
                     settings.build.kit.models = ["post:iwz_post_hatch_body", ...]; port_report.json holds triangles, sizes, materials
Steps: art -> Blender -> env-model port (t7_env_port.py, not patched) -> glass swap (stock mo/glass_clear_model_no_imp).
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser('~')
BLENDER = os.environ.get('IWZ_BLENDER') or os.path.join(HOME, 'Documents', 'IW7-Tools', 'blender-4.5.15', 'blender-4.5.15-windows-x64', 'blender.exe')
ENV_MODEL = os.environ.get('IWZ_ENV_MODEL') or os.path.join(HOME, 'Documents', 'IW7-Products', 'x64-zt-extensions', 'tools-source', 'asset-bridge', 'env-model')
TEMPLATES = os.environ.get('IWZ_TEMPLATES') or os.path.join(HOME, 'Documents', 'IW7-Runtime', 'iwz-map-ref-a', 'dump', 'techsets_cp_zmb')
TEXCONV = os.environ.get('IWZ_TEXCONV') or os.path.join(HOME, 'Documents', 'IW7-Tools', 'texconv-may2026', 'texconv.exe')

# name -> collision (voxel size in inches) or None; the moving parts and the glass have none
MODELS = {
    'iwz_post_hatch_body': 4, 'iwz_post_hatch_door': None, 'iwz_post_gauge_needle': None, 'iwz_post_dial_pointer': None,
    'iwz_post_lamp_amber': None, 'iwz_post_lamp_green': None, 'iwz_post_lamp_red': None,
    'iwz_post_capsule': None, 'iwz_post_tube_256': 8, 'iwz_post_tube_elbow': 8, 'iwz_post_tube_window_256': 8,
    'iwz_post_lever': 4, 'iwz_post_lever_handle': None,
}


def run(cmd, **kw):
    print('>', ' '.join(str(c) for c in cmd))
    r = subprocess.run([str(c) for c in cmd], **kw)
    if r.returncode:
        raise SystemExit('step failed (%d): %s' % (r.returncode, cmd[0]))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('out_root')
    ap.add_argument('--copy')
    ap.add_argument('--renders', action='store_true')
    ap.add_argument('--only')
    a = ap.parse_args(argv)
    root = os.path.abspath(a.out_root)
    art, auth, port = os.path.join(root, 'art'), os.path.join(root, 'authored'), os.path.join(root, 'port')
    for p in (BLENDER, TEXCONV, TEMPLATES, ENV_MODEL):
        if not os.path.exists(p):
            raise SystemExit('missing: %s (set IWZ_BLENDER / IWZ_TEXCONV / IWZ_TEMPLATES / IWZ_ENV_MODEL)' % p)
    run([sys.executable, '-B', os.path.join(HERE, 'make_post_art.py'), art] + (['--copy', a.copy] if a.copy else []))
    cmd = [BLENDER, '-b', '--factory-startup', '-P', os.path.join(HERE, 'post_models.py'), '--', '--art', art, '--out', auth]
    if a.renders:
        cmd += ['--renders', os.path.join(root, 'renders')]
    if a.only:
        cmd += ['--only', a.only]
    run(cmd, stdout=subprocess.DEVNULL)
    names = [n for n in MODELS if os.path.exists(os.path.join(auth, n + '.glb'))]
    os.makedirs(os.path.join(port, 'gw', 'models'), exist_ok=True)           # an empty export_dir: every part is an authored glb
    manifest = {'export_dir': os.path.join(port, 'gw'), 'templates': TEMPLATES, 'texconv': TEXCONV, 'prefix': 'mo/t7e_', 'texture_size': 1024,
                'models': [dict(name=n, parts=[{'glb': os.path.join(auth, n + '.glb')}],
                                **({'collision': {'voxel': MODELS[n], 'exclude': ['glass']}} if MODELS[n] else {})) for n in names]}
    mpath = os.path.join(root, 'port.json')
    json.dump(manifest, open(mpath, 'w'), indent=1)
    run([sys.executable, '-B', os.path.join(ENV_MODEL, 't7_env_port.py'), '--manifest', mpath, '--out', port])
    run([sys.executable, '-B', os.path.join(HERE, 'swap_glass.py'), port, '--env-model', ENV_MODEL])
    rep = json.load(open(os.path.join(port, 'port_report.json')))
    print('%-28s %6s %s' % ('model', 'tris', 'materials'))
    for m in rep['models']:
        print('%-28s %6s %s' % (m['name'], m['lods'][0]['tris'] if m['lods'] else '?', len(m['materials'])))
    print('dump root:', port)


if __name__ == '__main__':
    main()
