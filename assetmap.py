# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 the Toon Studio authors. Free software under the GNU GPL v3 or later, see LICENSE.
"""Where the example scenes find their assets. Default: the pinned CC0 set the studio downloads (KayKit city, characters and forest, Poly Haven rocks, ground textures and sky),
laid out under $TOON_SCENE_ASSETS (city/, char/, forest/, ph/<id>/, tex/, sky.hdr). No Quaternius file is needed by any scene.
Stylised plants come from the KayKit Forest Nature Pack (forest/); Poly Haven supplies the scanned rocks, the ground textures and the sky, which do not clash with stylised geometry.
Quaternius animals are OPTIONAL: they appear only when the user points $TOON_QUATERNIUS at a folder they supplied themselves; otherwise they are skipped."""
import os
A = os.environ.get("TOON_SCENE_ASSETS") or os.environ.get("TOON_ASSETS") or "/tmp"
CITY = A + "/city/"
FOREST = A + "/forest/"
CHAR = A + "/char/"
HDRI = A + "/sky.hdr"
QDIR = os.environ.get("TOON_QUATERNIUS")
_PH = {"CommonTree_1.glb": "quiver_tree_01", "CommonTree_3.glb": "quiver_tree_02", "BirchTree_2.glb": "quiver_tree_02",
       "Rock_1.glb": "rock_07", "Rock_2.glb": "rock_09", "BushBerries_1.glb": "shrub_03",
       "Flowers.glb": "flower_gazania", "Grass.glb": "grass_bermuda_01"}
def nat(name):
    """Poly Haven stand-in for a nature prop name used by the scenes"""
    i = _PH[name]; return "%s/ph/%s/%s_1k.gltf" % (A, i, i)
def forest(name):
    """KayKit Forest Nature Pack glTF (CC0, Kay Lousberg) for stylised trees, bushes and grass. name has no extension, e.g. "Tree_1_A"."""
    return "%s/forest/%s.gltf" % (A, name)

def animal(name):
    """path of a user-supplied Quaternius animal, or None (the scene then leaves the animal out)"""
    if QDIR and os.path.exists(os.path.join(QDIR, name)): return os.path.join(QDIR, name)
    return None
