// Fork and rear shock of the downhill bikes (foxino-ride*.glb, rob|bear|hare-lite*.glb). Copy into the game as you like.
// const sus = suspension(riderScene, 'foxino');  every frame: sus(front, rear)   metres of the bike's own frame, 0 = free .. 0.045 = pushed right in (never more).
// The wheels come up, the frame and the rider stay where they are. So also let the whole rider sink: sus() returns { down, pitch } for the group the rider hangs in:
//   group.position.y -= down;  group.rotation.x += pitch (radians, + = nose down)   (down is in metres of the scene, the size 1.3 is in it)
const SIZE = { foxino: .795, rob: .66, bear: .825, hare: .902 }, WHEELBASE = .614;
export function suspension(scene, who, k = 1.3) {
  const n = (x) => scene.getObjectByName(x), slide = n('fork_slide'), swing = n('swing'), shock = n('shock'), y0 = slide.position.y, z0 = slide.position.z, S = SIZE[who] * k;
  return (front, rear) => {
    front = Math.min(Math.max(front, 0), .045); rear = Math.min(Math.max(rear, 0), .045);
    slide.position.y = y0 + .941 * front; slide.position.z = z0 + .3386 * front;                       // the lower legs and the front wheel run up the fork tubes
    const a = rear / .2539, c = Math.cos(a), s = Math.sin(a), y = .128 - .096 * c - .06 * s, z = .108 - .096 * s + .06 * c;
    swing.rotation.x = -a; shock.rotation.x = Math.atan2(y, z); shock.scale.z = Math.hypot(y, z) / .17102;      // the swing arm with the rear wheel turns up, the shock gets shorter (the light bikes have the shock on the swing: the node is empty there)
    return { down: S * (.941 * front + rear) / 2, pitch: (.941 * front - rear) / WHEELBASE };
  };
}
