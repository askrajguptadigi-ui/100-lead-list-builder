#!/bin/sh
# Rebuilds the example sheets and the two zip files in dist/.
set -e
cd "$(dirname "$0")"
NAME=100-lead-list-builder
PLUGIN=plugins/$NAME
for plan in examples/*/plan.json; do
  python3 "$PLUGIN/skills/$NAME/scripts/build_lists.py" "$plan" --out "$(dirname "$plan")" > /dev/null
done
python3 - "$PLUGIN" "$NAME" <<'PY'
import sys, zipfile
from pathlib import Path
plugin, name = Path(sys.argv[1]), sys.argv[2]
Path("dist").mkdir(exist_ok=True)
def pack(target, root):
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(root[0].rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts and ".claude-plugin" not in f.parts:
                info = zipfile.ZipInfo(str(f.relative_to(root[1])), (2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, f.read_bytes())
pack(f"dist/{name}-claude-skill.zip", (plugin / "skills" / name, plugin / "skills"))
pack(f"dist/{name}-chatgpt-plugin.zip", (plugin, plugin))
PY
echo "Built examples and dist."
