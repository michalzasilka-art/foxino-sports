// a test helper (never loaded by the game): the clock stepped by hand, so a picture shows exactly the moment asked for.  await import('/sports/snow/dt2-step.js'); await STEP(1.2); await UNTIL('fly', 0.5)
const raf = window.requestAnimationFrame.bind(window); let hand = false, now = 0, Q = []; window.requestAnimationFrame = (f) => { if (hand) { Q.push(f); return 0; } return raf(f); };
const mc = () => new Promise((r) => { const c = new MessageChannel(); c.port1.onmessage = () => r(); c.port2.postMessage(0); });
window.PEAK = {}; window.ERR = []; addEventListener('error', (e) => ERR.push(e.message)); addEventListener('unhandledrejection', (e) => ERR.push(String(e.reason && e.reason.stack || e.reason).slice(0, 300)));
window.HAND = async (on = true) => { hand = on; if (!on) { const L = Q; Q = []; L.forEach((f) => raf(f)); } else { await new Promise((r) => setTimeout(r, 60)); now = performance.now(); } };
const one = async () => { now += 1000 / 60 + 0.001; const L = Q; Q = []; for (const f of L) f(now); await mc(); const k = `${DT2.S.shot}`; PEAK[k] = Math.max(PEAK[k] || 0, SNOW.tris || 0); };
window.STEP = async (sec) => { for (let i = 0; i < sec * 60; i++) await one(); return info(); };
window.UNTIL = async (f, max = 20) => { const g = typeof f === 'function' ? f : (S) => S.shot === f; let n = 0; while (!g(DT2.S) && n++ < max * 60) await one(); return info(); };
const info = () => { const S = DT2.S; return `${S.phase} ${S.shot} ${S.st.toFixed(2)}s q${S.qi + 1} sw ${S.sweep || '-'} pts ${S.players.map((P) => P.score).join('/')} streak ${S.me.streak} tris ${SNOW.tris} T ${SNOW.T.toFixed(1)} ${ERR.join(' | ')}`; };
