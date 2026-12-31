// SET — town park: a lawn with a paved path, hedges and a white fence, trees, street lamps, benches and flower beds.
// The bench the story uses stands at (-3.2, -1.4) facing the camera (+Z). Used at night and again in the morning.
import * as THREE from "three";
import { noiseCanvas, toTexture } from "../tex/textures";
import { rng } from "../core/rng";
import { kitModel } from "./kitModels";

export type ParkParams = { lamps?: boolean; seed?: number };

const cube = new THREE.BoxGeometry(1, 1, 1);

const tree = (x: number, z: number, s: number, seed: number) => {
  const g = new THREE.Group(), r = rng(seed);
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.55 * s, 0.75 * s, 5.2 * s, 8), new THREE.MeshStandardMaterial({ color: "#6a4428", roughness: 0.95 }));
  trunk.position.y = 2.6 * s; g.add(trunk);
  const greens = ["#2f7a3a", "#3f9448", "#276634", "#4aa856"];
  for (let i = 0; i < 4; i++) {
    const blob = new THREE.Mesh(new THREE.IcosahedronGeometry((2.4 + r() * 0.8) * s, 1), new THREE.MeshStandardMaterial({ color: greens[i % greens.length], roughness: 0.9 }));
    blob.position.set((r() - 0.5) * 2.2 * s, (5.4 + i * 1.15) * s, (r() - 0.5) * 2.0 * s);
    blob.castShadow = true; g.add(blob);
  }
  g.position.set(x, 0, z);
  g.traverse((o) => { o.castShadow = true; o.receiveShadow = true; });
  return g;
};

const bush = (x: number, z: number, w: number, seed: number) => {
  const g = new THREE.Group(), r = rng(seed);
  for (let i = 0; i < 4; i++) {
    const b = new THREE.Mesh(new THREE.IcosahedronGeometry(w * (0.35 + r() * 0.15), 1), new THREE.MeshStandardMaterial({ color: i % 2 ? "#2f7a3a" : "#3c8f46", roughness: 0.9 }));
    b.position.set((i - 1.5) * w * 0.34, w * 0.26, (r() - 0.5) * w * 0.3); b.castShadow = true; g.add(b);
  }
  g.position.set(x, 0, z);
  return g;
};

const flowerBed = (x: number, z: number, w: number, seed: number) => {
  const g = new THREE.Group(), r = rng(seed);
  const base = new THREE.Mesh(cube, new THREE.MeshStandardMaterial({ color: "#4a8a4a", roughness: 0.95 }));
  base.scale.set(w, 0.55, 1.7); base.position.set(x, 0.28, z); base.castShadow = true; g.add(base);
  const cols = ["#ff5a6a", "#ffd23a", "#ff8ac2", "#ffffff", "#ff8a3a", "#b06cff"];
  for (let i = 0; i < Math.round(w * 2); i++) {
    const col = cols[Math.floor(r() * cols.length)];
    const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.26 + r() * 0.12, 0), new THREE.MeshStandardMaterial({ color: col, emissive: new THREE.Color(col), emissiveIntensity: 0.25, roughness: 0.6 }));
    f.position.set(x + (r() - 0.5) * (w - 0.5), 0.82 + r() * 0.2, z + (r() - 0.5) * 1.3); g.add(f);
  }
  return g;
};

const houseRow = (seed: number, lampsOn: boolean) => {
  const g = new THREE.Group(), r = rng(seed);
  const walls = ["#7a5a5a", "#5a6a8a", "#6a7a5a", "#8a6a4a", "#4a5a6a"];
  const n = 14;
  for (let i = 0; i < n; i++) {
    const w = 11 + r() * 7, h = 10 + r() * 9, x = (i - n / 2) * 14 + (r() - 0.5) * 5, z = -64 - r() * 10;
    const body = new THREE.Mesh(cube, new THREE.MeshStandardMaterial({ color: walls[i % walls.length], roughness: 0.95 }));
    body.scale.set(w, h, 10); body.position.set(x, h / 2, z); g.add(body);
    const roof = new THREE.Mesh(new THREE.ConeGeometry(Math.SQRT1_2, 1, 4), new THREE.MeshStandardMaterial({ color: "#2e3a5a", roughness: 0.9 }));
    roof.rotation.y = Math.PI / 4; roof.scale.set(w * 1.1, h * 0.5, 11); roof.position.set(x, h + h * 0.25, z); g.add(roof);
    for (let a = 0; a < 3; a++) for (let b = 0; b < 2; b++) {
      const on = r() < (lampsOn ? 0.75 : 0.25);
      const win = new THREE.Mesh(cube, new THREE.MeshStandardMaterial({ color: on ? "#ffe2a0" : "#1c2a40", emissive: new THREE.Color(on ? "#ffc46a" : "#0c1626"), emissiveIntensity: on ? 1.6 : 0.2 }));
      win.scale.set(1.3, 1.7, 0.2); win.position.set(x + (a - 1) * w * 0.27, h * (0.32 + b * 0.36), z + 5.08); g.add(win);
    }
  }
  return g;
};

export const buildPark = (scene: THREE.Scene, p: ParkParams) => {
  const seed = p.seed ?? 17, lampsOn = p.lamps !== false;
  const grassCanvas = noiseCanvas({ size: 512, seed: seed + 1, dark: "#2c5a2c", light: "#5a9a48", baseCells: 26, octaves: 4, contrast: 1.25, grain: 0.35 });
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(500, 500), new THREE.MeshStandardMaterial({ map: toTexture(grassCanvas, [60, 60]), roughness: 0.95 }));
  grass.rotation.x = -Math.PI / 2; grass.receiveShadow = true; scene.add(grass);

  // paved path running left to right behind the bench
  const concrete = noiseCanvas({ size: 256, seed: seed + 3, dark: "#8a8478", light: "#c8c0b0", baseCells: 14, octaves: 4, contrast: 1.15, grain: 0.3 });
  const path = new THREE.Mesh(new THREE.PlaneGeometry(160, 3.8), new THREE.MeshStandardMaterial({ map: toTexture(concrete, [40, 1]), roughness: 0.9 }));
  path.rotation.x = -Math.PI / 2; path.position.set(0, 0.03, -5.6); path.receiveShadow = true; scene.add(path);
  // curb edges of the path
  const curbM = new THREE.MeshStandardMaterial({ color: "#b0a898", roughness: 0.9 });
  for (const z of [-7.55, -3.65]) {
    const c = new THREE.Mesh(cube, curbM); c.scale.set(160, 0.22, 0.32); c.position.set(0, 0.11, z); c.receiveShadow = true; scene.add(c);
  }

  // white picket fence and hedge along the far side of the path
  const fenceM = new THREE.MeshStandardMaterial({ color: "#f2efe6", roughness: 0.7 });
  for (let x = -26; x <= 26; x += 1.15) {
    const post = new THREE.Mesh(cube, fenceM); post.scale.set(0.34, 2.2, 0.16); post.position.set(x, 1.1, -8.4); post.castShadow = true; scene.add(post);
    const tip = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.36, 4), fenceM); tip.position.set(x, 2.38, -8.4); tip.rotation.y = Math.PI / 4; scene.add(tip);
  }
  for (const y of [0.8, 1.65]) {
    const rail = new THREE.Mesh(cube, fenceM); rail.scale.set(54, 0.18, 0.12); rail.position.set(0, y, -8.32); scene.add(rail);
  }
  scene.add(bush(-17, -10.4, 5.5, seed + 5), bush(16, -10.4, 6, seed + 7), bush(30, -9.5, 7, seed + 9), bush(-32, -9.5, 7, seed + 11));
  for (const [x, z] of [[3.4, -9.8], [-12, -10.8], [-26, -10.5], [22, -10.6], [38, -10], [-40, -10]]) {
    const b = bush(x, z, 1.6, seed + Math.round(x * 3)); scene.add(b);
  }

  // trees behind the fence and at the sides
  const trees: [number, number, number][] = [[-10, -13, 1.15], [1, -15, 1.3], [12, -13, 1.1], [-22, -16, 1.35], [24, -16, 1.3], [-34, -13, 1.1], [36, -12, 1.05], [-19, 3.5, 1.0], [19.5, 2.5, 1.1], [-30, 1, 1.2], [30, -2, 1.2]];
  trees.forEach(([x, z, s], i) => scene.add(tree(x, z, s, seed + i * 5)));

  // story-kit street lamps with a warm lantern bulb and a point light
  for (const [x, z, yaw] of [[-8.6, -2.6, 0.35], [5.8, -2.8, -0.35], [-20, -2.2, 0.3], [18, -2.4, -0.3]] as const) {
    const lamp = kitModel("streetLamp", { tint: "#7a8496", roughness: 0.55 });
    lamp.position.set(x, 0, z); lamp.rotation.y = yaw; scene.add(lamp);
    const bulbPos = [x + Math.sin(yaw) * 2.1, 19.6, z + Math.cos(yaw) * 2.1];
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.62, 14, 10), new THREE.MeshStandardMaterial({ color: "#fff2c8", emissive: new THREE.Color("#ffd98a"), emissiveIntensity: lampsOn ? 2.2 : 0.2, roughness: 0.3 }));
    bulb.position.set(bulbPos[0], bulbPos[1], bulbPos[2]); scene.add(bulb);
    const light = new THREE.PointLight("#ffd08a", lampsOn ? 150 : 0, 46, 1.8);
    light.position.set(bulbPos[0], bulbPos[1] - 0.6, bulbPos[2]); scene.add(light);
  }

  // the story bench: a code-built wooden slat bench. Origin = the hip line of the sitters (z = 0),
  // seat top at y = 0.98 where the sit clip puts the hips, backrest behind it at z = -1.0.
  const buildBench = (bx: number, bz: number, yaw: number) => {
    const g = new THREE.Group();
    const plank = new THREE.MeshStandardMaterial({ color: "#c9853f", roughness: 0.8 });
    const plankTop = new THREE.MeshStandardMaterial({ color: "#d99a55", roughness: 0.8 });
    const frame = new THREE.MeshStandardMaterial({ color: "#5a3a22", roughness: 0.85 });
    const put = (m: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, rx = 0) => {
      const b = new THREE.Mesh(cube, m); b.scale.set(w, h, d); b.position.set(x, y, z); b.rotation.x = rx; b.castShadow = true; b.receiveShadow = true; g.add(b);
    };
    for (const [z, m] of [[-0.48, plank], [0.16, plankTop], [0.80, plankTop]] as const) put(m, 4.7, 0.16, 0.58, 0, 0.9, z);
    for (const [y, m] of [[1.78, plank], [2.34, plankTop], [2.9, plankTop]] as const) put(m, 4.7, 0.48, 0.14, 0, y, -0.98, -0.14);
    for (const x of [-2.25, 2.25]) {
      put(frame, 0.24, 2.9, 0.24, x, 1.45, -1.02);                     // back posts
      put(frame, 0.24, 0.9, 0.24, x, 0.45, 0.86);                      // front legs
      put(frame, 0.24, 0.9, 0.24, x, 0.45, -0.62);                     // back legs
      put(frame, 0.26, 0.18, 2.3, x, 1.56, 0.08);                      // armrests
      put(frame, 0.2, 0.62, 0.2, x, 1.24, 1.0);                        // armrest front posts
    }
    put(frame, 4.7, 0.22, 0.22, 0, 0.78, 0.86);
    put(frame, 4.7, 0.22, 0.22, 0, 0.78, -0.62);
    g.position.set(bx, 0, bz); g.rotation.y = yaw; scene.add(g);
  };
  buildBench(-3.2, -1.35, 0);
  buildBench(9.5, -2.1, -0.3);

  // flower beds and small bushes around the bench
  scene.add(flowerBed(-10.2, -1.9, 3.4, seed + 21), flowerBed(3.6, -1.9, 3.2, seed + 23), flowerBed(-3.2, -9.6, 4.0, seed + 25));
  for (const [x, z, s] of [[-14.5, 0.8, 1.4], [14, 0.2, 1.6], [-24, -1, 1.8], [25, -2, 1.8]]) scene.add(bush(x, z, s, seed + Math.round(x * 5)));

  // a small welcome sign by the path
  const signPost = new THREE.Mesh(cube, new THREE.MeshStandardMaterial({ color: "#6a4a2a", roughness: 0.9 }));
  signPost.scale.set(3.8, 2.2, 0.24); signPost.position.set(4.6, 3.6, -8.0); scene.add(signPost);
  const leg = new THREE.Mesh(cube, new THREE.MeshStandardMaterial({ color: "#6a4a2a", roughness: 0.9 }));
  leg.scale.set(0.32, 3.4, 0.32); leg.position.set(4.6, 1.7, -8.05); scene.add(leg);

  scene.add(houseRow(seed + 40, lampsOn));

  // firefly-like warm dots hanging around the lamps at night
  if (lampsOn) {
    const dotM = new THREE.SpriteMaterial({ color: new THREE.Color("#ffe6a0").multiplyScalar(1.6), transparent: true, opacity: 0.85, depthWrite: false });
    const r = rng(seed + 77);
    for (let i = 0; i < 18; i++) {
      const s = new THREE.Sprite(dotM);
      s.position.set((r() - 0.5) * 30, 2 + r() * 5, (r() - 0.5) * 8 - 1);
      s.scale.setScalar(0.16 + r() * 0.14); scene.add(s);
    }
  }
};
