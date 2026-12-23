# sh g.sh <OUT> <group ...> [small]    build and pack in one turn of the queue; KEEP=1 keeps the turn (for pictures right after)
O="$1"; shift; H="C:/Users/micha/Pictures/Claude Folder/Main Session/night/tools/heavy.cjs"; D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; M="$D/../../sports/snow/models/hp3"; G=""; S=""
for g in "$@"; do [ "$g" = small ] && S=1 || G="$G $g"; done
node "$H" take BG
[ -n "$G" ] && "$B" -b --factory-startup --threads 2 -P "$D/hu_build.py" -- "$O" $G 2>&1 | grep -E "BUILD|BOX|Error|error|File|Trace|line" | grep -v INFO
[ -n "$G" ] && for i in 1 2 3; do node "$D/hu_pack.cjs" "$O" "$M" $G && break; done
[ -n "$S" ] && COURSE="$M/course.json" "$B" -b --factory-startup --threads 2 -P "$D/hu_small.py" -- "$O" 2>&1 | grep -vE "^Blender|^$" && node "$D/hu_small_pack.cjs" "$O" "$M"
node "$D/../hp3/ulist.cjs"
[ -n "$KEEP" ] || node "$H" free BG
