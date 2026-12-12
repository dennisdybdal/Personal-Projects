#!/bin/bash
# Installs Blender's Python module (bpy) in a cloud session. Takes about 15 seconds. Run once per session.
set -e
python3 -c "import bpy" 2>/dev/null && { echo "bpy is already installed"; exit 0; }
pip install --quiet bpy numpy || pip install --quiet --break-system-packages bpy numpy
python3 -c "import bpy; print('Blender', bpy.app.version_string, 'ready')"
