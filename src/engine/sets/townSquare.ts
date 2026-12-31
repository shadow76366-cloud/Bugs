// SET — day town square: pale stone slabs, a ring of bright painted town houses, the old clock tower
// (reused from the Nora project's street, same measurements), a fountain, bunting, flower beds and the law sign.
// The subject stands near the origin facing +Z; the camera looks along -Z; ground is y = 0.
import * as THREE from "three";
import { makeCanvas, noiseCanvas, toTexture } from "../tex/textures";
import { hash01, rng } from "../core/rng";
import { buildLawSign } from "./lawSign";
import { kitModel } from "./kitModels";

export type TownSquareParams = { sign?: boolean; lit?: number; seed?: number };

const slabCanvas = (seed: number) => {
  const S = 1024, { canvas, ctx } = makeCanvas(S), r = rng(seed), n = 8, w = S / n;
  ctx.fillStyle = "#b9a488"; ctx.fillRect(0, 0, S, S);
  const tones = ["#e8d2a8", "#dcbf94", "#f0dcb8", "#d2b488", "#e6c8a0", "#c9a882"];
  for (let row = 0; row < n; row++) for (let col = 0; col < n; col++) {
    ctx.fillStyle = tones[Math.floor(r() * tones.length)];
    const off = (row % 2) * (w / 2);
    ctx.fillRect(((col * w + off) % S) + 4, row * w + 4, w - 8, w - 8);
    if (((col * w + off) % S) + w > S) ctx.fillRect(((col * w + off) % S) - S + 4, row * w + 4, w - 8, w - 8);
  }
  // little pebbles and wear marks
  for (let i = 0; i < 700; i++) {
    ctx.globalAlpha = 0.12 + r() * 0.15;
    ctx.fillStyle = r() < 0.5 ? "#8a745c" : "#fff6e2";
    ctx.beginPath(); ctx.arc(r() * S, r() * S, 1 + r() * 3, 0, Math.PI * 2); ctx.fill();
  }
  ctx.globalAlpha = 1;
  return canvas;
};

const HOUSE = new THREE.BoxGeometry(1, 1, 1);
const ROOF = new THREE.ConeGeometry(Math.SQRT1_2, 1, 4);

const house = (x: number, z: number, w: number, d: number, h: number, wall: string, roof: string, lit: number, seed: number, yaw = 0) => {
  const g = new THREE.Group();
  const wallM = new THREE.MeshStandardMaterial({ color: wall, roughness: 0.88 });
  const body = new THREE.Mesh(HOUSE, wallM); body.scale.set(w, h, d); body.position.y = h / 2;
  const rf = new THREE.Mesh(ROOF, new THREE.MeshStandardMaterial({ color: roof, roughness: 0.8 })); rf.rotation.y = Math.PI / 4;
  const holder = new THREE.Group(); holder.add(rf); holder.scale.set(w * 1.12, h * 0.55, d * 1.12); holder.position.y = h + h * 0.275;
  g.add(body, holder);
  // trim, door and glowing windows on the front (+Z) face
  const trimM = new THREE.MeshStandardMaterial({ color: "#f6efe2", roughness: 0.7 });
  const door = new THREE.Mesh(HOUSE, new THREE.MeshStandardMaterial({ color: "#6a3f2a", roughness: 0.7 }));
  door.scale.set(1.9, 3.4, 0.25); door.position.set(-w * 0.22, 1.7, d / 2 + 0.05); g.add(door);
  const doorFrame = new THREE.Mesh(HOUSE, trimM); doorFrame.scale.set(2.4, 3.9, 0.18); doorFrame.position.set(-w * 0.22, 1.95, d / 2 + 0.02); g.add(doorFrame);
  const cols = Math.max(2, Math.round(w / 3.4)), rows = Math.max(2, Math.round(h / 3.6));
  for (let a = 0; a < cols; a++) for (let b = 0; b < rows; b++) {
    const wx = ((a + 0.5) / cols - 0.5) * w * 0.82 + w * 0.08, wy = ((b + 0.55) / rows) * h * 0.86;
    if (wy < 3.6 && wx < 0) continue;
    const isLit = hash01(a * 7 + b * 13 + seed, seed) < lit;
    const win = new THREE.Mesh(HOUSE, new THREE.MeshStandardMaterial({ color: isLit ? "#ffe0a0" : "#5a7fa8", roughness: 0.35, emissive: new THREE.Color(isLit ? "#ffc46a" : "#223a5a"), emissiveIntensity: isLit ? 1.3 : 0.25 }));
    win.scale.set(1.25, 1.6, 0.2); win.position.set(wx, wy, d / 2 + 0.08); g.add(win);
    const fr = new THREE.Mesh(HOUSE, trimM); fr.scale.set(1.6, 1.95, 0.14); fr.position.set(wx, wy, d / 2 + 0.04); g.add(fr);
  }
  g.position.set(x, 0, z); g.rotation.y = THREE.MathUtils.degToRad(yaw);
  g.traverse((o) => { o.castShadow = true; o.receiveShadow = true; });
  return g;
};

/** the old clock tower, same measurements as the Nora street (TX 3.5, TZ -44 there), moved to (x, z) */
export const buildClockTower = (x: number, z: number) => {
  const g = new THREE.Group();
  const bx = (px: number, py: number, pz: number, sx: number, sy: number, sz: number, color: string, glow = 0) => {
    const m = new THREE.Mesh(HOUSE, new THREE.MeshStandardMaterial({ color, roughness: 0.85, emissive: new THREE.Color(color), emissiveIntensity: glow }));
    m.position.set(px, py, pz); m.scale.set(sx, sy, sz); m.castShadow = true; m.receiveShadow = true; g.add(m); return m;
  };
  bx(0, 1.3, 0, 8.2, 2.6, 8.2, "#6e6a76");                    // plinth
  bx(0, 13.1, 0, 6.0, 21.0, 6.0, "#b9b2c2");                  // shaft
  bx(0, 8.4, 0, 6.7, 0.6, 6.7, "#d2cad8");                    // stone bands
  bx(0, 15.0, 0, 6.7, 0.6, 6.7, "#d2cad8");
  bx(0, 23.2, 0, 6.9, 0.7, 6.9, "#8e8698");
  bx(0, 26.2, 0, 6.9, 5.4, 6.9, "#a49cb4");                   // clock room
  // clock face (+Z): dark bezel, warm lit dial, two hands
  const bezel = new THREE.Mesh(new THREE.CylinderGeometry(2.55, 2.55, 0.2, 28), new THREE.MeshStandardMaterial({ color: "#2f2a38", roughness: 0.5 }));
  bezel.rotation.x = Math.PI / 2; bezel.position.set(0, 26.2, 3.52); g.add(bezel);
  const dial = new THREE.Mesh(new THREE.CylinderGeometry(2.15, 2.15, 0.24, 28), new THREE.MeshStandardMaterial({ color: "#ffe9b0", emissive: new THREE.Color("#ffd27a"), emissiveIntensity: 0.9, roughness: 0.4 }));
  dial.rotation.x = Math.PI / 2; dial.position.set(0, 26.2, 3.6); g.add(dial);
  const handM = new THREE.MeshStandardMaterial({ color: "#2a2030", roughness: 0.5 });
  const h1 = new THREE.Mesh(HOUSE, handM); h1.scale.set(0.3, 1.6, 0.14); h1.position.set(-0.28, 26.85, 3.8); h1.rotation.z = THREE.MathUtils.degToRad(-20); g.add(h1);
  const h2 = new THREE.Mesh(HOUSE, handM); h2.scale.set(0.24, 1.15, 0.14); h2.position.set(0.42, 26.4, 3.8); h2.rotation.z = THREE.MathUtils.degToRad(70); g.add(h2);
  for (const [sx, sz] of [[-3.1, 3.1], [3.1, 3.1], [-3.1, -3.1], [3.1, -3.1]]) bx(sx, 29.4, sz, 1.2, 1.1, 1.2, "#8e8698");
  bx(0, 29.3, 0, 7.6, 0.7, 7.6, "#4a5a82");                   // slate roof, stepped
  bx(0, 30.1, 0, 6.2, 1.1, 6.2, "#46547a");
  bx(0, 31.2, 0, 4.4, 1.2, 4.4, "#425078");
  bx(0, 32.4, 0, 2.6, 1.3, 2.6, "#3e4c74");
  bx(0, 34.0, 0, 0.5, 2.4, 0.5, "#f2c14a");                   // gold spire
  bx(-1.6, 18.0, 3.06, 1.0, 2.0, 0.16, "#ffd890", 0.9);       // warm lit windows
  bx(1.6, 18.0, 3.06, 1.0, 2.0, 0.16, "#ffd890", 0.9);
  bx(0, 11.0, 3.06, 1.0, 1.8, 0.16, "#ffd890", 0.8);
  // a bright flower box under the clock
  bx(0, 22.6, 3.3, 5.2, 0.5, 0.8, "#3f8f4a");
  for (let i = 0; i < 9; i++) bx(-2.4 + i * 0.6, 23.05, 3.36, 0.42, 0.42, 0.42, ["#ff5a6a", "#ffd23a", "#ff8ac2", "#ffffff"][i % 4], 0.3);
  g.position.set(x, 0, z);
  return g;
};

const bunting = (x0: number, z0: number, x1: number, z1: number, y: number, n: number) => {
  const g = new THREE.Group();
  const colors = ["#ff4a5a", "#ffd23a", "#3aa0ff", "#43d17a", "#ff8a3a", "#b06cff"];
  const midX = (x0 + x1) / 2, midZ = (z0 + z1) / 2, len = Math.hypot(x1 - x0, z1 - z0), yaw = Math.atan2(x1 - x0, z1 - z0);
  for (let i = 0; i < n; i++) {
    const u = (i + 0.5) / n, sag = Math.sin(u * Math.PI) * 0.9;
    const flag = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.9, 0.06), new THREE.MeshStandardMaterial({ color: colors[i % colors.length], roughness: 0.7, emissive: new THREE.Color(colors[i % colors.length]), emissiveIntensity: 0.15 }));
    flag.position.set(x0 + (x1 - x0) * u, y - sag, z0 + (z1 - z0) * u);
    flag.rotation.y = yaw; flag.castShadow = true; g.add(flag);
  }
  const poleM = new THREE.MeshStandardMaterial({ color: "#7a5a3a", roughness: 0.8 });
  for (const [px, pz] of [[x0, z0], [x1, z1]]) {
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.2, y + 0.6, 8), poleM);
    pole.position.set(px, (y + 0.6) / 2, pz); pole.castShadow = true; g.add(pole);
  }
  void midX; void midZ; void len;
  return g;
};

const flowers = (x: number, z: number, w: number, d: number, seed: number) => {
  const g = new THREE.Group(), r = rng(seed);
  const bed = new THREE.Mesh(HOUSE, new THREE.MeshStandardMaterial({ color: "#4a9a52", roughness: 0.9 }));
  bed.scale.set(w, 0.7, d); bed.position.set(x, 0.35, z); bed.castShadow = true; g.add(bed);
  const cols = ["#ff5a6a", "#ffd23a", "#ff8ac2", "#ffffff", "#ff8a3a", "#b06cff"];
  const n = Math.round(w * d * 1.2);
  for (let i = 0; i < n; i++) {
    const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.28 + r() * 0.14, 0), new THREE.MeshStandardMaterial({ color: cols[Math.floor(r() * cols.length)], roughness: 0.6, emissive: new THREE.Color(cols[Math.floor(r() * cols.length)]), emissiveIntensity: 0.2 }));
    f.position.set(x + (r() - 0.5) * (w - 0.6), 0.95 + r() * 0.25, z + (r() - 0.5) * (d - 0.5)); f.castShadow = true; g.add(f);
  }
  return g;
};

const fountain = (x: number, z: number) => {
  const g = new THREE.Group();
  const stone = new THREE.MeshStandardMaterial({ color: "#e2d6c2", roughness: 0.8 });
  const base = new THREE.Mesh(new THREE.CylinderGeometry(4.2, 4.5, 1.1, 28), stone); base.position.y = 0.55; g.add(base);
  const water = new THREE.Mesh(new THREE.CylinderGeometry(3.7, 3.7, 0.2, 28), new THREE.MeshStandardMaterial({ color: "#4fc3e8", roughness: 0.2, emissive: new THREE.Color("#3ab0e0"), emissiveIntensity: 0.5 })); water.position.y = 1.12; g.add(water);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.9, 3.0, 14), stone); stem.position.y = 2.5; g.add(stem);
  const bowl = new THREE.Mesh(new THREE.CylinderGeometry(1.9, 1.1, 0.6, 20), stone); bowl.position.y = 4.1; g.add(bowl);
  const bowlWater = new THREE.Mesh(new THREE.CylinderGeometry(1.65, 1.65, 0.18, 20), new THREE.MeshStandardMaterial({ color: "#6fd6f2", emissive: new THREE.Color("#4ab8e0"), emissiveIntensity: 0.6, roughness: 0.2 })); bowlWater.position.y = 4.42; g.add(bowlWater);
  const top = new THREE.Mesh(new THREE.ConeGeometry(0.5, 1.4, 12), stone); top.position.y = 5.2; g.add(top);
  g.position.set(x, 0, z);
  g.traverse((o) => { o.castShadow = true; o.receiveShadow = true; });
  return g;
};

export const buildTownSquare = (scene: THREE.Scene, p: TownSquareParams) => {
  const seed = p.seed ?? 31, lit = p.lit ?? 0.25;
  const slab = slabCanvas(seed);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshStandardMaterial({ map: toTexture(slab, [22, 22]), roughness: 0.9 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  // painted houses around the square, staggered in depth so the skyline is full
  const houses: [number, number, number, number, number, string, string, number][] = [
    [-27, -34, 13, 11, 17, "#f2a65a", "#c43a3a", 0],
    [-13.5, -33, 12, 10, 20, "#5ec4c8", "#2e6f8a", 0],
    [23, -34, 14, 11, 18, "#f27a8a", "#7a2a5a", 0],
    [37, -31, 13, 10, 15, "#ffd052", "#c85a2a", 0],
    [-38, -26, 12, 10, 14, "#b98af0", "#4a3a8a", 0],
    [-24, -12, 11, 10, 16, "#6ad08a", "#2e7a52", -32],
    [26, -13, 11, 10, 16, "#ff9a4a", "#8a3a2a", 32],
    [14, -30, 10, 9, 13, "#f0e0a0", "#b04a4a", 0],
    [-2, -33, 10, 9, 14, "#9ad0f0", "#3a5a9a", 0],
  ];
  houses.forEach((h, i) => scene.add(house(h[0], h[1], h[2], h[3], h[4], h[5], h[6], lit, seed + i * 7, h[7])));

  scene.add(buildClockTower(8, -33));
  scene.add(fountain(1.5, -15));
  scene.add(flowers(-10.5, -7.5, 5.0, 2.2, seed + 3));
  scene.add(flowers(11.5, -8.5, 4.6, 2.2, seed + 9));
  scene.add(flowers(-13, 4.5, 4.0, 2.0, seed + 15));

  // bunting across the square
  scene.add(bunting(-14, -18, 16, -18, 10.5, 26));
  scene.add(bunting(-16, -5, -8, -19, 9.0, 12));
  scene.add(bunting(16, -5, 8, -19, 9.0, 12));

  // story-kit converted props: street lamps (with a warm bulb) and benches
  for (const [x, z, yaw] of [[-13, -10, 0.5], [15, -11, -0.5], [-12, 6, 0.9], [14, 6, -0.9]] as const) {
    const lamp = kitModel("streetLamp", { tint: "#8a94a8", roughness: 0.6 });
    lamp.position.set(x, 0, z); lamp.rotation.y = yaw; lamp.scale.setScalar(0.95);
    scene.add(lamp);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.55, 14, 10), new THREE.MeshStandardMaterial({ color: "#fff2c8", emissive: new THREE.Color("#ffd98a"), emissiveIntensity: 1.8, roughness: 0.3 }));
    bulb.position.set(x + Math.sin(yaw) * 0 + 0, 0.95 * 20.0, z + 0.95 * 2.2 * Math.cos(yaw)); // the lamp's lantern hangs from its arm
    scene.add(bulb);
    const glow = new THREE.PointLight("#ffc878", 30 + 210 * Math.max(0, Math.min(1, p.lit ?? 0.15)), 50, 1.7); // warm lamp pool, stronger in the evening
    glow.position.copy(bulb.position);
    scene.add(glow);
  }
  for (const [x, z, yaw] of [[-9.5, -3.5, 0.25], [10.5, -4.5, -0.25]] as const) {
    const bench = kitModel("parkBench", { tint: "#d8a070" });
    bench.position.set(x, 0, z); bench.rotation.y = yaw; bench.scale.setScalar(0.82);
    scene.add(bench);
  }
  if (p.sign !== false) {
    const sign = buildLawSign();
    sign.position.set(-4.2, 0, -8.6);
    sign.scale.setScalar(1.15);
    scene.add(sign);
  }
};
