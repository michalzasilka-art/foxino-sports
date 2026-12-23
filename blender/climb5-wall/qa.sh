#!/bin/sh
# sh qa.sh      the asset check of the plain walls, one line for each fault that is not a leaf
cd "$(dirname "$0")"; O="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/f-tmp/wall"
SPLIT=1 LONG=60000 "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P qa.py -- "$O" $@ </dev/null 2>&1 | grep QA > "$O/../qa.txt"
node -e "
const t=require('fs').readFileSync(process.argv[1],'utf8');console.log((t.match(/QAW.*/g)||[]).join('\n'));for(const l of t.split('\n').filter(x=>/^QA /.test(x))){const e=l.match(/errors \d+ (\[.*?\]) \| z-/);const L=e?JSON.parse(e[1]):[];const g=(k)=>L.filter(x=>k.test(x));console.log(l.slice(0,12),L.length,'errors: z-fighting',g(/z-f/).length,'floating leaves',g(/float.*Leaf/).length,'other',g(/^(?!z-f|float.*Leaf)/).length);for(const x of [...g(/z-f/),...g(/^(?!z-f|float.*Leaf)/),...g(/float.*Leaf/).slice(0,8)]) console.log('  ',x);const w=(l.match(/'W1_\d+_(Grass)': \{'faces_against_normals': (\d+)/g)||[]).map(x=>+x.match(/(\d+)\$/)[1]).reduce((a,b)=>a+b,0);console.log('   grass faces against their normals',w)}" "$O/../qa.txt"
