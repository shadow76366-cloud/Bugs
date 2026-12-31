// SET — the mayor's office: a warm panelled room with a wood floor, a red carpet, a big desk, a high-backed chair,
// a night-city window, a mayor portrait, a law certificate, flags, a banker lamp and story-kit bookshelf and clock.
// The mayor stands behind the desk around (0, -5.6); visitors stand in front at z ~ -1.5..-2.5; the camera at +Z.
import * as THREE from "three";
import { makeCanvas, noiseCanvas, toTexture } from "../tex/textures";
import { kitModel } from "./kitModels";

export type MayorOfficeParams = { seed?: number };

const cube = new THREE.BoxGeometry(1, 1, 1);

const textCanvas = (w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void) => {
  const { canvas, ctx } = makeCanvas(w, h);
  draw(ctx, w, h);
  return canvas;
};

const mayorPortrait = () => textCanvas(384, 480, (g, w, h) => {
  g.fillStyle = "#3a5a9a"; g.fillRect(0, 0, w, h);
  g.fillStyle = "#f2c14a"; g.fillRect(0, h * 0.82, w, h * 0.18);
  // shoulders in a purple coat
  g.fillStyle = "#5a2aa0"; g.beginPath(); g.roundRect(w * 0.2, h * 0.58, w * 0.6, h * 0.34, 24); g.fill();
  g.fillStyle = "#f2c14a"; g.beginPath(); g.arc(w * 0.5, h * 0.72, 12, 0, Math.PI * 2); g.fill();
  // face
  g.fillStyle = "#f5cdb0"; g.beginPath(); g.roundRect(w * 0.3, h * 0.22, w * 0.4, h * 0.36, 34); g.fill();
  g.fillStyle = "#2a1c18"; g.beginPath(); g.ellipse(w * 0.42, h * 0.36, 10, 14, 0, 0, Math.PI * 2); g.ellipse(w * 0.58, h * 0.36, 10, 14, 0, 0, Math.PI * 2); g.fill();
  g.fillStyle = "#3a2418"; g.beginPath(); g.ellipse(w * 0.5, h * 0.48, 34, 9, 0, 0, Math.PI * 2); g.fill(); // moustache
  // top hat
  g.fillStyle = "#1c1a20"; g.fillRect(w * 0.26, h * 0.1, w * 0.48, 12); g.fillRect(w * 0.34, 0, w * 0.32, h * 0.11);
});

const lawCertificate = () => textCanvas(420, 320, (g, w, h) => {
  g.fillStyle = "#fbf3dc"; g.fillRect(0, 0, w, h);
  g.strokeStyle = "#c8901c"; g.lineWidth = 10; g.strokeRect(10, 10, w - 20, h - 20);
  g.textAlign = "center"; g.fillStyle = "#3a2a1a";
  g.font = "900 54px sans-serif"; g.fillText("THE LAW", w / 2, 96);
  g.fillStyle = "#2a6f54"; g.font = "900 48px sans-serif"; g.fillText("3 DATES BY 18", w / 2, 176);
  g.fillStyle = "#7a2e3a"; g.font = "700 28px sans-serif"; g.fillText("— THE MAYOR —", w / 2, 246);
});

const nightWindow = () => textCanvas(256, 384, (g, w, h) => {
  const sky = g.createLinearGradient(0, 0, 0, h); sky.addColorStop(0, "#14224a"); sky.addColorStop(0.7, "#3a4a8a"); sky.addColorStop(1, "#7a5a8a");
  g.fillStyle = sky; g.fillRect(0, 0, w, h);
  const rnd = (i: number) => Math.abs(Math.sin(i * 127.1) * 43758.5453) % 1;
  for (let i = 0; i < 9; i++) {
    const bw = 26 + rnd(i) * 20, bh = 80 + rnd(i + 9) * 150, bx = i * 29 - 6;
    g.fillStyle = ["#1a2440", "#222c4c", "#161e36"][i % 3]; g.fillRect(bx, h - bh, bw, bh);
    for (let a = 0; a < 3; a++) for (let b = 0; b < Math.floor(bh / 30); b++) if (rnd(i * 17 + a * 5 + b) < 0.6) { g.fillStyle = "#ffd98a"; g.fillRect(bx + 5 + a * 9, h - bh + 8 + b * 26, 6, 10); }
  }
  g.fillStyle = "#ffe066"; g.beginPath(); g.arc(w * 0.78, h * 0.2, 22, 0, Math.PI * 2); g.fill();
});

const clockFace = () => textCanvas(256, 256, (g, w, h) => {
  g.fillStyle = "#fff8e8"; g.fillRect(0, 0, w, h);
  g.fillStyle = "#f2efe8"; g.beginPath(); g.arc(w / 2, h / 2, w * 0.46, 0, Math.PI * 2); g.fill();
  g.strokeStyle = "#2a2420"; g.lineWidth = 10; g.beginPath(); g.arc(w / 2, h / 2, w * 0.44, 0, Math.PI * 2); g.stroke();
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; g.strokeStyle = "#2a2420"; g.lineWidth = 6; g.beginPath(); g.moveTo(w / 2 + Math.cos(a) * w * 0.34, h / 2 + Math.sin(a) * h * 0.34); g.lineTo(w / 2 + Math.cos(a) * w * 0.41, h / 2 + Math.sin(a) * h * 0.41); g.stroke(); }
  g.lineWidth = 12; g.beginPath(); g.moveTo(w / 2, h / 2); g.lineTo(w / 2 + 36, h / 2 - 44); g.stroke();
  g.lineWidth = 8; g.beginPath(); g.moveTo(w / 2, h / 2); g.lineTo(w / 2 - 54, h / 2 - 30); g.stroke();
});

export const buildMayorsOffice = (scene: THREE.Scene, p: MayorOfficeParams) => {
  const seed = p.seed ?? 51;
  const add = (geo: THREE.BufferGeometry, mat: THREE.Material, sx: number, sy: number, sz: number, x: number, y: number, z: number, ry = 0) => {
    const m = new THREE.Mesh(geo, mat); m.scale.set(sx, sy, sz); m.position.set(x, y, z); m.rotation.y = ry;
    m.castShadow = true; m.receiveShadow = true; scene.add(m); return m;
  };
  // floor: warm wood planks
  const planks = noiseCanvas({ size: 512, seed: seed + 2, dark: "#6e4626", light: "#a8733e", baseCells: 4, octaves: 5, contrast: 1.5, grain: 0.4 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 26), new THREE.MeshStandardMaterial({ map: toTexture(planks, [6, 6]), roughness: 0.6 }));
  floor.rotation.x = -Math.PI / 2; floor.position.z = 1; floor.receiveShadow = true; scene.add(floor);

  // walls
  const wallM = new THREE.MeshStandardMaterial({ color: "#e9d6ae", roughness: 0.9 });
  const wainM = new THREE.MeshStandardMaterial({ color: "#7a4a2a", roughness: 0.75 });
  const goldM = new THREE.MeshStandardMaterial({ color: "#e8c15a", roughness: 0.4, metalness: 0.35 });
  add(cube, wallM, 28, 14, 0.8, 0, 7, -10.4);                     // back wall
  add(cube, wainM, 28, 3.4, 0.96, 0, 1.7, -10.36);               // wainscot
  add(cube, goldM, 28, 0.26, 1.0, 0, 3.45, -10.32);              // gold rail
  add(cube, wallM, 0.8, 14, 24, -14.2, 7, 1); add(cube, wallM, 0.8, 14, 24, 14.2, 7, 1);
  add(cube, wainM, 0.96, 3.4, 24, -14.16, 1.7, 1); add(cube, wainM, 0.96, 3.4, 24, 14.16, 1.7, 1);
  add(cube, goldM, 1.0, 0.26, 24, -14.12, 3.45, 1); add(cube, goldM, 1.0, 0.26, 24, 14.12, 3.45, 1);
  add(cube, new THREE.MeshStandardMaterial({ color: "#d8c8a8", roughness: 0.9 }), 30, 0.4, 26, 0, 14.2, 1); // ceiling

  // red carpet from the desk to the camera
  const carpet = add(cube, new THREE.MeshStandardMaterial({ color: "#b02030", roughness: 0.95 }), 5.4, 0.06, 22, 0, 0.04, 0.5);
  carpet.castShadow = false;
  add(cube, goldM, 0.3, 0.07, 22, -2.85, 0.045, 0.5).castShadow = false;
  add(cube, goldM, 0.3, 0.07, 22, 2.85, 0.045, 0.5).castShadow = false;

  // tall window with a night city view on the back wall (left)
  const winTex = toTexture(nightWindow());
  add(cube, goldM, 5.4, 7.4, 0.3, -8.2, 8.0, -10.0);
  const pane = new THREE.Mesh(new THREE.PlaneGeometry(4.7, 6.7), new THREE.MeshStandardMaterial({ map: winTex, emissive: new THREE.Color("#ffffff"), emissiveMap: winTex, emissiveIntensity: 0.85, roughness: 0.3 }));
  pane.position.set(-8.2, 8.0, -9.82); scene.add(pane);
  add(cube, goldM, 0.22, 6.7, 0.16, -8.2, 8.0, -9.78);
  add(cube, goldM, 4.7, 0.22, 0.16, -8.2, 8.0, -9.78);

  // mayor portrait in a gold frame (right of centre)
  add(cube, goldM, 4.6, 5.6, 0.28, 7.6, 8.6, -10.0);
  const portrait = new THREE.Mesh(new THREE.PlaneGeometry(3.9, 4.9), new THREE.MeshStandardMaterial({ map: toTexture(mayorPortrait()), roughness: 0.7 }));
  portrait.position.set(7.6, 8.6, -9.84); scene.add(portrait);
  // name plaque under the portrait
  add(cube, goldM, 2.6, 0.7, 0.2, 7.6, 5.4, -9.95);
  const plaque = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 0.55), new THREE.MeshStandardMaterial({ color: "#2a2030", roughness: 0.5 }));
  plaque.position.set(7.6, 5.4, -9.84); scene.add(plaque);
  const plaqueText = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 0.34), new THREE.MeshStandardMaterial({ map: toTexture(textCanvas(256, 64, (g, w, h) => { g.fillStyle = "#2a2030"; g.fillRect(0, 0, w, h); g.fillStyle = "#ffe066"; g.font = "900 44px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("MAYOR", w / 2, h / 2 + 2); })), roughness: 0.5 }));
  plaqueText.position.set(7.6, 5.4, -9.82); scene.add(plaqueText);

  // law certificate on the back wall near the window
  add(cube, goldM, 3.6, 2.8, 0.2, -2.9, 9.0, -10.0);
  const cert = new THREE.Mesh(new THREE.PlaneGeometry(3.1, 2.3), new THREE.MeshStandardMaterial({ map: toTexture(lawCertificate()), roughness: 0.7 }));
  cert.position.set(-2.9, 9.0, -9.88); scene.add(cert);

  // flags either side of the desk
  for (const sx of [-1, 1]) {
    const pole = add(new THREE.CylinderGeometry(0.12, 0.12, 10.5, 8), goldM, 1, 1, 1, sx * 6.0, 5.25, -9.0);
    pole.castShadow = true;
    const flag = add(cube, new THREE.MeshStandardMaterial({ color: "#54249c", roughness: 0.85 }), 2.2, 3.0, 0.1, sx * 6.0 + 1.0 * sx, 8.4, -8.9);
    flag.castShadow = false;
    add(cube, goldM, 2.2, 0.18, 0.12, sx * 6.0 + 1.0 * sx, 9.9, -8.88).castShadow = false;
    const star = new THREE.Mesh(new THREE.CircleGeometry(0.42, 5), new THREE.MeshStandardMaterial({ color: "#ffd23a", roughness: 0.5 }));
    star.position.set(sx * 6.0 + 1.0 * sx, 8.4, -8.83); star.rotation.z = Math.PI; scene.add(star);
  }

  // story-kit bookshelf against the right wall, converted model
  const shelf = kitModel("bookshelf", { tint: "#e6c090", roughness: 0.75 });
  shelf.position.set(12.6, 0, -3.6); shelf.rotation.y = -Math.PI / 2; scene.add(shelf);
  // story-kit wall clock on the back wall
  const clock = kitModel("wallClock", { tint: "#ffe0a0", roughness: 0.5, emissive: "#ffcf80", emissiveIntensity: 0.25 });
  clock.position.set(2.4, 8.8, -9.86); clock.rotation.y = Math.PI / 2; clock.scale.setScalar(1.9); scene.add(clock);

  // the desk
  const woodM = new THREE.MeshStandardMaterial({ map: toTexture(noiseCanvas({ size: 256, seed: seed + 4, dark: "#5a3418", light: "#9a6234", baseCells: 3, octaves: 5, contrast: 1.5, grain: 0.35 }), [3, 1]), roughness: 0.5 });
  const darkWood = new THREE.MeshStandardMaterial({ color: "#5e3418", roughness: 0.55 });
  add(cube, woodM, 8.0, 0.45, 3.4, 0, 2.05, -4.6);               // desktop (low, so a standing figure behind it shows from the chest up)
  add(cube, darkWood, 7.4, 1.85, 0.4, 0, 0.93, -3.05);           // front panel
  add(cube, goldM, 7.5, 0.22, 0.46, 0, 1.58, -3.04);            // gold edge
  for (const sx of [-1, 1]) add(cube, darkWood, 0.7, 1.95, 3.1, sx * 3.6, 0.98, -4.7);
  const nameplate = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.72), new THREE.MeshStandardMaterial({ map: toTexture(textCanvas(256, 72, (g, w, h) => { g.fillStyle = "#2a2030"; g.fillRect(0, 0, w, h); g.strokeStyle = "#e8c15a"; g.lineWidth = 5; g.strokeRect(4, 4, w - 8, h - 8); g.fillStyle = "#ffe066"; g.font = "900 42px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("MAYOR", w / 2, h / 2 + 2); })), roughness: 0.45 }));
  nameplate.position.set(-2.5, 2.85, -2.82); scene.add(nameplate);
  // desk items: papers, stamp, gavel, gold bell
  const paperM = new THREE.MeshStandardMaterial({ color: "#fbf6ea", roughness: 0.8 });
  for (const [x, z, ry] of [[-2.4, -4.2, 0.2], [-2.1, -4.7, -0.15], [2.5, -4.1, 0.35]] as const) add(cube, paperM, 1.4, 0.08, 1.0, x, 2.31, z, ry);
  add(cube, new THREE.MeshStandardMaterial({ color: "#d42a3a", roughness: 0.5 }), 0.55, 0.5, 0.55, -2.3, 2.55, -4.4);
  add(cube, new THREE.MeshStandardMaterial({ color: "#7a3a1a", roughness: 0.5 }), 0.85, 0.3, 0.4, 2.5, 2.45, -4.5);
  add(cube, goldM, 0.3, 0.16, 0.22, 2.5, 2.67, -4.5);
  // banker lamp
  add(new THREE.CylinderGeometry(0.28, 0.42, 0.24, 12), goldM, 1, 1, 1, 3.7, 2.39, -5.6);
  add(new THREE.CylinderGeometry(0.08, 0.08, 1.2, 8), goldM, 1, 1, 1, 3.7, 3.05, -5.6);
  const shade = add(new THREE.CylinderGeometry(0.55, 0.9, 0.65, 16, 1, true), new THREE.MeshStandardMaterial({ color: "#3f8f5a", emissive: new THREE.Color("#2a8a4a"), emissiveIntensity: 0.6, roughness: 0.4, side: THREE.DoubleSide }), 1, 1, 1, 3.7, 3.95, -5.2);
  shade.rotation.x = 0.25;
  const lampLight = new THREE.PointLight("#ffe0a8", 42, 26, 1.8); lampLight.position.set(3.5, 3.9, -4.8); scene.add(lampLight);

  // high-backed mayor's chair behind the desk
  const leather = new THREE.MeshStandardMaterial({ color: "#7a1f2c", roughness: 0.6 });
  add(cube, leather, 2.7, 5.4, 0.7, 0, 4.7, -7.0);
  add(cube, leather, 2.7, 0.55, 2.6, 0, 1.75, -6.2);
  add(cube, darkWood, 3.1, 0.35, 3.0, 0, 1.42, -6.2);
  for (const [x, z] of [[-1.2, -7.1], [1.2, -7.1], [-1.2, -5.3], [1.2, -5.3]]) add(cube, darkWood, 0.32, 1.45, 0.32, x, 0.72, z);
  for (const sx of [-1, 1]) add(cube, leather, 0.4, 0.9, 2.4, sx * 1.55, 2.55, -6.2);
  for (const sx of [-1, 1]) { const ball = new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), goldM); ball.position.set(sx * 1.35, 7.55, -6.95); scene.add(ball); }
};
