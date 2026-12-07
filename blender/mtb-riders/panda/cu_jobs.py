# cu_jobs.py <p2 p3.json> <new p3.json> <clips a,b,...> <out dir> <jobs_before.json> <jobs_after.json>: close-up jobs for closeup.py,
# camera at the leg: for each clip, pass 2's worst body-in-bike frame and point, rendered before (pass-2 GLB) and after (new GLB)
# from the side and from below, plus the new GLB's own worst frame (side) so the remaining worst spot is seen too.
import sys, json
P2 = json.load(open(sys.argv[1]))['clips']; NW = json.load(open(sys.argv[2]))['clips']
clips = sys.argv[3].split(','); out = sys.argv[4].rstrip('/')
jb, ja = [], []
for c in clips:
    w = max(P2[c]['rows'], key=lambda r: r['bib']); at = w['bib_at']
    for v in ('side', 'low'):
        jb.append(dict(clip=c, frame=w['i'], part=at['part'], at=at['at'], view=v, dist=0.42, out='%s/cu_%s_before_%s.png' % (out, c, v)))
        ja.append(dict(clip=c, frame=w['i'], part=at['part'], at=at['at'], view=v, dist=0.42, out='%s/cu_%s_after_%s.png' % (out, c, v)))
    n = max(NW[c]['rows'], key=lambda r: r['bib']); an = n['bib_at']
    if an and an.get('at'):
        ja.append(dict(clip=c, frame=n['i'], part=an['part'], at=an['at'], view='side', dist=0.42, out='%s/cu_%s_newworst_side.png' % (out, c)))
json.dump(jb, open(sys.argv[5], 'w'), indent=1); json.dump(ja, open(sys.argv[6], 'w'), indent=1)
print('jobs', len(jb), len(ja))
