# sh g.sh <OUT> <group ...>    build and pack in one turn of the queue
O="$1"; shift; H="C:/Users/micha/Pictures/Claude Folder/Main Session/night/tools/heavy.cjs"; D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
node "$H" take BG; "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --threads 2 -P "$D/hu_build.py" -- "$O" "$@" 2>&1 | grep -E "BUILD|BOX|Error|error|File|Trace|line"; for i in 1 2 3; do node "$D/hu_pack.cjs" "$O" "$D/../../sports/snow/models/hp3" "$@" && break; done; [ -n "$KEEP" ] || node "$H" free BG
