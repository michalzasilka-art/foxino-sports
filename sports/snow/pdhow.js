// PADDLING CLASS: the "how to" at the start (Michal, 2026-12-07 night: "a little graphically interesting explaining at the start, make it swifter").
// The board (pdcast.js) and every phone (paddling.js ?cls=1) show it at the same moment for the same HOW_T seconds: a rhythm bar whose marker sweeps
// into the green, a finger taps, IN RHYTHM!, the little boat surges ahead; two short lines say the rest. Then the quick 3-2-1 (CD_T each).
export const HOW_T = 3.6, CD_T = 0.6;
let css = false;
function addCss() {
  if (css) return; css = true; const st = document.createElement('style'); st.textContent = `
  .pdHow{position:fixed;inset:0;z-index:60;display:flex;align-items:center;justify-content:center;pointer-events:none;font-family:'Lilita One',sans-serif;color:#10313d;animation:pdhIn .3s ease-out both}
  .pdHow.out{animation:pdhOut .35s ease-in both}
  .pdHow .cdh{width:min(86vw,560px);padding:16px 20px 18px;border-radius:22px;background:linear-gradient(180deg,#f7fcfa,#d8efe9);border:6px solid #3fd27a;box-shadow:0 0 0 4px #10313d,0 9px 0 4px #10313d;text-align:center;transform-origin:50% 60%}
  .pdHow.big .cdh{width:min(62vw,1100px);padding:26px 40px 30px;border-width:8px}
  .pdHow.big h2{font-size:clamp(40px,6.4vw,92px)}
  .pdHow.big .sb{font-size:clamp(18px,2.2vw,34px)}
  .pdHow.big .demo{height:clamp(120px,13vw,200px)}
  .pdHow.big .bar s{font-size:clamp(14px,1.6vw,26px)}
  .pdHow.big .ok{font-size:clamp(20px,2.4vw,38px)}
  .pdHow.big .fg{font-size:clamp(40px,4.4vw,70px)}
  .pdHow.big .bt{font-size:clamp(34px,3.6vw,58px)}
  .pdHow.big .mk{width:10px;margin-left:-5px}
  .pdHow.big .ln{font-size:clamp(20px,2.4vw,40px);gap:8px}
  .pdHow h2{margin:0;font-weight:400;font-size:clamp(26px,7vmin,46px);letter-spacing:1px;color:#fff;-webkit-text-stroke:2px #10313d;paint-order:stroke;text-shadow:0 4px 0 #10313d}
  .pdHow .sb{margin:2px 0 4px;font-family:Nunito,sans-serif;font-weight:900;font-size:clamp(13px,3.4vmin,20px);opacity:.85;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .pdHow .demo{position:relative;height:clamp(92px,19vmin,130px);margin:0 4px 6px}
  .pdHow .bar{position:absolute;left:0;right:0;top:40%;height:28%;display:flex;border-radius:12px;overflow:hidden;box-shadow:0 0 0 3px #10313d}
  .pdHow .bar s{text-decoration:none;display:flex;align-items:center;justify-content:center;font-size:clamp(10px,2.4vmin,15px);color:#fff;letter-spacing:.5px;white-space:nowrap;-webkit-text-stroke:1px #10313d;paint-order:stroke}
  .pdHow .bar .r{flex:15;background:#ff5a6e}.pdHow .bar .y{flex:20;background:#ffc23a}.pdHow .bar .g{flex:30;background:#3fd27a;animation:pdhG ${HOW_T}s both}
  .pdHow .mk{position:absolute;top:33%;height:42%;width:6px;margin-left:-3px;border-radius:3px;background:#fff;box-shadow:0 0 0 3px #10313d;left:2%;animation:pdhMk ${HOW_T}s both}
  .pdHow .fg{position:absolute;left:50%;top:62%;font-size:clamp(26px,6.5vmin,44px);margin-left:-.4em;animation:pdhFg ${HOW_T}s both}
  .pdHow .ok{position:absolute;left:50%;top:2%;transform:translateX(-50%);padding:2px 12px 3px;border-radius:999px;background:#3fd27a;color:#fff;-webkit-text-stroke:1px #10313d;paint-order:stroke;font-size:clamp(14px,3.6vmin,24px);box-shadow:0 0 0 3px #10313d;white-space:nowrap;animation:pdhOk ${HOW_T}s both}
  .pdHow .bt{position:absolute;left:0;bottom:-14%;font-size:clamp(22px,5.5vmin,36px);animation:pdhBt ${HOW_T}s both}
  .pdHow .ln{display:flex;flex-direction:column;gap:4px;font-family:Nunito,sans-serif;font-weight:900;font-size:clamp(15px,4vmin,22px);line-height:1.2;text-align:left;margin-top:14px!important;margin:0 auto;width:fit-content}
  .pdHow .ln b{color:#1c9a55}
  @keyframes pdhIn{from{opacity:0;transform:scale(.86)}to{opacity:1;transform:none}}
  @keyframes pdhOut{to{opacity:0;transform:scale(1.06)}}
  @keyframes pdhMk{0%{left:2%}38%{left:50%}100%{left:50%}}
  @keyframes pdhFg{0%,30%{opacity:0;transform:translateY(14px)}38%{opacity:1;transform:translateY(0) scale(1)}43%{transform:translateY(-6px) scale(.82)}50%,88%{opacity:1;transform:none}100%{opacity:0}}
  @keyframes pdhG{0%,40%{filter:none}46%{filter:brightness(1.5) saturate(1.3)}60%,100%{filter:brightness(1.12)}}
  @keyframes pdhOk{0%,41%{opacity:0;transform:translateX(-50%) scale(.4)}48%{opacity:1;transform:translateX(-50%) scale(1.15)}54%,92%{opacity:1;transform:translateX(-50%) scale(1)}100%{opacity:0}}
  @keyframes pdhBt{0%{left:0%}40%{left:16%}62%{left:70%}100%{left:84%}}
  `; document.head.appendChild(st);
}
const esc = (t) => String(t ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
// shows the card for HOW_T s; resolves when it has gone. o: { title, sub, big (the board: larger) }
export function showHowTo(o = {}) {
  addCss(); const el = document.createElement('div'); el.className = 'pdHow' + (o.big ? ' big' : '');
  el.innerHTML = `<div class="cdh"><h2>${esc(o.title || 'HOW TO PADDLE')}</h2><div class="sb">${esc(o.sub || '')}</div>
    <div class="demo"><div class="bar"><s class="r"></s><s class="y">FAST</s><s class="g">IN RHYTHM</s><s class="y">LATE</s><s class="r"></s></div><i class="mk"></i><span class="ok">PERFECT! 🥁</span><span class="fg">👆</span><span class="bt">🚣</span></div>
    <div class="ln"><span>👆 Tap the right word when the marker is in the <b>GREEN</b></span><span>🚣 Your boat is as fast as your <b>whole crew</b></span></div></div>`;
  document.body.appendChild(el);
  return new Promise((res) => { setTimeout(() => el.classList.add('out'), (HOW_T - 0.35) * 1000); setTimeout(() => { el.remove(); res(); }, HOW_T * 1000); });
}
