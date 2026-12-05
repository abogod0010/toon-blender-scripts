#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 the Toon Studio authors. Free software under the GNU GPL v3 or later, see LICENSE.
"""Self test: renders the example scene and the example character with Blender and checks that PNG files appear.
Needs only Blender (4.2 LTS tested) and Python 3. Usage: python3 selftest.py /path/to/blender"""
import subprocess, sys, os, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
B = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('BLENDER', 'blender')
out = tempfile.mkdtemp(prefix='toon_blender_selftest_')
jobs = {
 'scene': [B, '-b', '-P', HERE + '/scene3d.py', '--', 'scene=' + HERE + '/examples/scene_example.json', 'kits=' + HERE + '/examples/kits_example.json', 'here=' + HERE, 'out=' + out + '/scene_', 'w=320', 'h=180', 'spp=8', 'still=0.5'],
 'character': [B, '-b', '-P', HERE + '/char3d.py', '--', 'spec=' + HERE + '/examples/character_example.json', 'angle=0', 'out=' + out + '/char.png', 'spp=6', 'w=320', 'h=320'],
}
bad = 0
for n, cmd in jobs.items():
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    ok = any(f.startswith(n[:4]) and f.endswith('.png') for f in os.listdir(out))
    print(n, 'OK' if ok else 'FAILED'); bad += (not ok)
    if not ok: print(r.stdout[-400:], r.stderr[-400:])
print('output folder:', out); sys.exit(1 if bad else 0)
