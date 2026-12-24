window.D = () => DAY.update(0.01, [null, null]);
window.BASE = async () => { const { fit, dress } = await import('/__check/future.js?v=1'); const m = await import('/shared/future/figs.js'); E.camera = cam; window.FIG = await m.makeFigures({ E, low: false }); for (const w of ['a', 'b']) dress(FIG[w].root, { keep: 1 });
  await LOAD('/shared/future/models/kit.glb'); await MORE('/shared/future/models/kit.glb', 'h:', { colour: 0xe8622e }); await MORE('/shared/future/models/kit.glb', 'c:', { colour: 0x6fa8f4 });
  const g = await LL.loadAsync('/shared/future/models/kit.glb?n'); g.scene.updateMatrixWorld(true); const N = 0xd6cbbf; fit(g.scene, { one: true, colour: 0xf0a04a, colours: { 1: N, 2: N, 3: N }, plain: /word|face/ }); K['n:gate'] = g.scene.children.find((q) => q.name === 'gate');
  PLANETS.hc1 = { ...PLANETS[1], big: { ...PLANETS[1].big, at: [0, -75] }, moons: [] }; OPEN('hc1', { turn: 180 }); };
window.UP = async () => { for (const n of Object.keys(K)) if (!/^[hcn]:/.test(n) && /^(zip|slider|hot|cold|heart|planet|rainbow)/.test(n)) delete K[n]; const f = (window.PACKED ? '/tinyteam2/models/hotcold.glb?' : '/__check/hc.glb?') + Date.now(); await MORE(f, '', {}); window.RAW = (await LL.loadAsync(f)).scene; const t = await (await fetch('/blender/tf-c/planet2/hc_scenes.js?' + Math.random())).text(); (0, eval)('{' + t + '}');
  window.Z = await import('/__check/zip.js?' + Date.now()); window.KIT3 = await import('/__check/kit.js'); };
window.ZIPS=(p,list,o={})=>{ const KK=KIT3.makeKit(RAW.clone(true),{ground:0xe9e4ee}); const z=Z.makeZip(KK,list,o); z.set(p); KK.done(); ADD(KK.root); ADD(z.root); KK.sort([]); window.zz=z; const s=COPY('slider',0,0,0), q=z.place(p); s.position.set(q.x,q.y,q.z); s.rotation.y=q.turn; return s; };
window.L_=['start','closed','closed','closed','closed','bend-left','closed','closed','closed','end'];
window.T3=()=>BOARD('h3',1800,1500,[
 [0,0,900,500,[0,9,-4],[0,0,12],55,'slider at 14 m',()=>{CLEAR();D(); ZIPS(14,L_);}],
 [900,0,900,500,[4,10,8],[3,0,27],55,'slider in the bend',()=>{CLEAR();D(); ZIPS(25,L_);}],
 [0,500,900,500,[0,4.6,2],[0,1.4,13],46,'slider, mouth open',()=>{CLEAR();D(); const s=ZIPS(14,L_); s.getObjectByName('slider-body').rotation.x=0.26; s.getObjectByName('slider-ring').rotation.x=0.35;}],
 [900,500,900,500,[-9,6,24],[0,0.8,13],46,'from behind',()=>{CLEAR();D(); ZIPS(14,L_);}],
 [0,1000,900,500,[7,2.4,6],[0,1.3,14],46,'side'],
 [900,1000,900,500,[4,9,20],[4,0,38],55,'closed',()=>{CLEAR();D(); ZIPS(99,L_);}]]);
window.GO = async () => { for (let i = 0; i < 60 && !window.READY; i++) await new Promise((r) => setTimeout(r, 250)); await BASE(); await UP(); for (const w of ['a', 'b']) S.remove(FIG[w].root); };
window.A1=[0,6.6,-13]; window.A2=[0,3.2,14];
window.T4=(n='h4')=>BOARD(n,1800,2020,[
 [0,0,1800,1010,A1,A2,54,'',()=>{SCENE(); WHO([3.9,0,5.2,0],[-3.9,0,5.2,0]);}],
 [0,1010,900,505,[4.9,3.4,-1],[3.6,1.7,12],50,'split screen',null,[[-4.9,3.4,-1],[-3.6,1.7,12]]],
 [900,1010,900,505,A1,A2,54,'Low',()=>{SCENE({low:true}); WHO([3.9,0,5.2,0],[-3.9,0,5.2,0]);}],
 [0,1515,900,505,[0,9,-62],[0,1,0],42,'first picture',()=>{for(const w of ['a','b']) S.remove(FIG[w].root); FIRST();}],
 [900,1515,900,505,[0,9,-62],[0,1,0],42,'last picture',()=>LAST()]]);
window.ONLY=async(low,two)=>{ for(const w of ['a','b']) S.remove(FIG[w].root); return (await BOARD('tmp',900,505,[[0,0,900,505,two?[4.9,3.4,-1]:A1,two?[3.6,1.7,12]:A2,two?50:54,'',()=>SCENE({low,kitOnly:true}),two?[[-4.9,3.4,-1],[-3.6,1.7,12]]:null]]))[0][1]; };
window.mood=(m,far='')=>{CLEAR();D(); for(const z of [-6,-2,2]) COPY('zip-closed',0,0,z); const s=COPY('slider'+far,0,0,-1), G=(n)=>s.getObjectByName('slider'+far+'-'+n); G('body').rotation.x=m.b||0; G('ring').rotation.x=m.r||0; for(const i of [1,2]){ const u=G('eye-'+i+'-upper'), l=G('eye-'+i+'-lower'); if(m.up!=null) u.rotation.x=m.up; if(m.lo!=null) l.rotation.x=m.lo; G('stalk-'+i).rotation.z=(i===1?-1:1)*(m.t||0); G('grip-'+i).position.x*=(m.g||1);} };
window.g2=(L)=>{CLEAR();D(); for(const [k,s] of [['hot',1],['cold',-1]]){ const g=COPY(k+'-ground',s*8,0,4); g.scale.set(1,1,2); for(const [n,x,y,z,a] of L) COPY(k+'-'+n,s*x,y,z,s*(a||0)); }};
window.T6=()=>BOARD('h6',1800,1000,[
 [0,0,600,500,[2.6,3.6,-9],[0,1.9,-1],44,'friendly',()=>mood({b:0.10})],
 [600,0,600,500,[2.6,3.6,-9],[0,1.9,-1],44,'laughs, pulls',()=>mood({b:0.30,r:0.5,up:0.12,lo:-0.35,t:0.12,g:1.08})],
 [1200,0,600,500,[2.6,3.6,-9],[0,1.9,-1],44,'tired, stuck',()=>mood({b:0,up:-0.55,t:-0.2})],
 [0,500,900,500,[0,4.6,-12],[0,2.6,3],48,'fall',()=>g2([['mesa-2',6,0,5],['fall',4.6,0,0.1],['dune-1',4.6,0,-6.5]])],
 [900,500,900,500,[0,7,-26],[0,3.6,3],36,'far forms',()=>g2([['mesa-2-far',6,0,5],['fall-far',4.6,0,0.1],['geyser-far',10.5,0,-0.6],['pool-far',7,0,-7],['volcano-small-far',2.6,0,-4]])]]);
window.T7=()=>BOARD('hc2',1800,2000,[
 [0,0,900,500,[0,4.4,-10.5],[0,2.0,3],50,'hot | cold: every pair has one outline',()=>g2([['mesa-1',6.4,0,3],['stones-1',2.8,0,-0.6],['stones-2',2.4,0,-5],['volcano-small',7.4,0,-3.0]])],
 [900,0,900,500,[0,5,-14],[0,3.0,3],50,'fall, geyser, dune',()=>g2([['mesa-2',6,0,6],['fall',4.6,0,1.1],['geyser',9.8,0,-0.6],['dune-1',4.6,0,-6]])],
 [0,500,900,500,[0,7,-9.5],[0,0,-1],50,'lake and floe',()=>g2([['pool',6,0,-1],['pool-small',2.9,0,5.6]])],
 [900,500,900,500,[0,9,-23],[0,5.4,6],50,'volcano, high mesa, drops and icicles',()=>g2([['volcano',9.8,0,2],['mesa-3',8,0,19],['drips',7,9.6,12.4]])],
 [0,1000,600,500,[2.6,3.6,-9],[0,1.9,-1],44,'the slider: friendly',()=>mood({b:0.10})],
 [600,1000,600,500,[2.6,3.6,-9],[0,1.9,-1],44,'laughs, pulls',()=>mood({b:0.30,r:0.5,up:0.12,lo:-0.35,t:0.12,g:1.08})],
 [1200,1000,600,500,[2.6,3.6,-9],[0,1.9,-1],44,'tired, stuck',()=>mood({b:0,up:-0.55,t:-0.2})],
 [0,1500,600,500,[0,10,-2],[0,0,14],55,'closed before him, open behind him',()=>{CLEAR();D(); ZIPS(14,L_);}],
 [600,1500,600,500,[-8,6,25],[0,0.8,14],50,'from behind',()=>{CLEAR();D(); ZIPS(14,L_);}],
 [1200,1500,600,500,[4,10,8],[3,0,27],55,'he goes round the bend',()=>{CLEAR();D(); ZIPS(25,L_);}]]);
window.T8=()=>BOARD('hc4',1800,2000,[
 [0,0,900,500,[0,4.4,-10.5],[0,2.0,3],50,'near: low mesa, small volcano',()=>g2([['mesa-1',6.4,0,3],['stones-1',2.8,0,-0.6],['stones-2',2.4,0,-5],['volcano-small',7.4,0,-3.0]])],
 [900,0,900,500,[0,5,-14],[0,3.0,3],50,'near: mesa 2, fall, geyser, dune',()=>g2([['mesa-2',6,0,6],['fall',4.6,0,1.1],['geyser',9.8,0,-0.6],['dune-1',4.6,0,-6]])],
 [0,500,900,500,[0,7,-9.5],[0,0,-1],50,'near: lakes',()=>g2([['pool',6,0,-1],['pool-small',2.9,0,5.6]])],
 [900,500,900,500,[0,9,-23],[0,5.4,6],50,'near: volcano, mesa 3',()=>g2([['volcano',9.8,0,2],['mesa-3',8,0,19],['drips',7,9.6,12.4]])],
 [0,1000,900,500,[0,5,-14],[0,3.0,3],50,'middle forms from close',()=>g2([['mesa-2-far',6,0,6],['fall-far',4.6,0,1.1],['geyser-far',9.8,0,-0.6],['dune-1-far',4.6,0,-6]])],
 [900,1000,900,500,[0,9,-23],[0,3.4,6],50,'middle: volcano, lakes',()=>g2([['volcano-far',9.8,0,6],['pool-far',6,0,-8],['mesa-3-far',8,0,19]])],
 [0,1500,900,500,[-1.5,2.2,-6],[-5.5,0.4,0],50,'floes from close',()=>g2([['pool',6,0,-1],['pool-small',2.9,0,5.6]])],
 [900,1500,900,500,[1.5,2.2,-6],[5.5,0.4,0],50,'crust from close',()=>g2([['pool',6,0,-1],['pool-small',2.9,0,5.6]])]]);
