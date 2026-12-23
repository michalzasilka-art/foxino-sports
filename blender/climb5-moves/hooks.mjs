// lets Node load the game's own browser files as they are: '/penalty/…' and '?v=' paths, no pictures, no sound, no page
import { registerHooks } from 'node:module'; import { pathToFileURL, fileURLToPath } from 'node:url'; import { readFileSync, existsSync } from 'node:fs'; import path from 'node:path';
export function hook(R, STUB) { const url = (p) => pathToFileURL(p).href, SITE = path.join(R, '../../site');
  registerHooks({
    resolve(spec, ctx, next) { let s = spec.split('?')[0]; if (/^node:|^[a-z_]+$/.test(s) && s !== 'three') return next(spec, ctx); if (/\.cjs$/.test(s)) return next(spec, ctx); const real = /\?real/.test(spec);
      if (!real) { if (/GLTFLoader\.js$/.test(s)) return { url: url(path.join(STUB, 'gltfwrap.mjs')), shortCircuit: true, format: 'module' }; if (/(^|\/)(sound|perf|fastask|climb5ui|climb5snd|flamekit|burst|summit|hearts)\.js$/.test(s)) return { url: url(path.join(STUB, 'stubs.mjs')), shortCircuit: true, format: 'module' }; }
      if (s === 'three') s = '/penalty/lib/three.module.min.js'; let p = s.startsWith('file:') ? fileURLToPath(s) : s.startsWith('/') && !/^\/[A-Z]:/i.test(s) ? path.join(R, s) : path.resolve(path.dirname(fileURLToPath(ctx.parentURL)), s); if (!existsSync(p) && s.startsWith('/adventures')) p = path.join(SITE, s);
      return { url: url(p), shortCircuit: true, format: 'module' }; },
    load(u, ctx, next) { if (u.startsWith('file:') && /\.m?js$/.test(u.split('?')[0])) return { format: 'module', shortCircuit: true, source: readFileSync(fileURLToPath(u.split('?')[0]), 'utf8') }; return next(u, ctx); } }); }
