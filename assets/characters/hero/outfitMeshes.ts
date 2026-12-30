// Sculpted 3D body garment relief meshes attached to the engine's existing skeleton pivots
// so collars, gold buttons, jacket hem, drawstrings, chunky rounded sleeves, shaped tan hands,
// flared baggy pants, and chunky white shoes animate cleanly with every pose.
import * as THREE from "three";
import { HERO_COLORS } from "./heroDef";

/** Build a softly rounded/beveled box geometry for chunky Roblox-style limbs & sleeves. */
function makeBeveledBox(w: number, h: number, d: number, bevel = 0.06): THREE.BufferGeometry {
  const hw = w * 0.5 - bevel;
  const hd = d * 0.5 - bevel;
  const s = new THREE.Shape();
  s.moveTo(-hw, -hd - bevel);
  s.lineTo(hw, -hd - bevel);
  s.quadraticCurveTo(hw + bevel, -hd - bevel, hw + bevel, -hd);
  s.lineTo(hw + bevel, hd);
  s.quadraticCurveTo(hw + bevel, hd + bevel, hw, hd + bevel);
  s.lineTo(-hw, hd + bevel);
  s.quadraticCurveTo(-hw - bevel, hd + bevel, -hw - bevel, hd);
  s.lineTo(-hw - bevel, -hd);
  s.quadraticCurveTo(-hw - bevel, -hd - bevel, -hw, -hd - bevel);
  const geo = new THREE.ExtrudeGeometry(s, {
    depth: h - bevel * 2,
    bevelEnabled: true,
    bevelThickness: bevel,
    bevelSize: bevel * 0.7,
    bevelSegments: 2,
    curveSegments: 6,
  });
  geo.center();
  // Rotate so extrusion axis (Z) runs vertically along Y
  geo.rotateX(Math.PI / 2);
  return geo;
}

/** High snug white jacket collar, gold buttons, jacket hem overhang, white waistband & drawstrings. */
export function buildTorsoDetails(): THREE.Group {
  const g = new THREE.Group();
  const whiteMat = new THREE.MeshStandardMaterial({ color: "#f2f4f8", roughness: 0.76, metalness: 0 });
  const shadeMat = new THREE.MeshStandardMaterial({ color: "#dce5ee", roughness: 0.78, metalness: 0 });
  const goldMat = new THREE.MeshStandardMaterial({ color: HERO_COLORS.buttonGold, roughness: 0.30, metalness: 0.76 });
  const sashMat = new THREE.MeshStandardMaterial({ color: "#eef2f7", roughness: 0.80, metalness: 0 });
  const loopMat = new THREE.MeshStandardMaterial({ color: "#151820", roughness: 0.82, metalness: 0 });

  // Softly beveled jacket upper shoulder trim (narrower than arms so shoulders separate cleanly!)
  const shoulderCap = new THREE.Mesh(makeBeveledBox(1.94, 0.16, 1.04, 0.085), whiteMat);
  shoulderCap.position.set(0, 3.96, 0);
  shoulderCap.castShadow = true;
  shoulderCap.receiveShadow = true;
  g.add(shoulderCap);

  // Snug stand-up collar sitting neatly below the chin so mouth & expressions stay clear
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.68, 0.14, 28, 1, false), whiteMat);
  collar.position.set(0, 3.98, 0.0);
  collar.scale.set(1.06, 1, 0.96);
  collar.castShadow = true;
  collar.receiveShadow = true;
  g.add(collar);

  // Tiny gold collar clasp button (character's left front, +X)
  const collarBtn = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.026, 12), goldMat);
  collarBtn.rotation.x = Math.PI / 2;
  collarBtn.position.set(0.24, 3.97, 0.62);
  g.add(collarBtn);

  // Raised 3D gold chest button on overlapping asymmetrical jacket flap (viewer's right = +X)
  const chestBtn = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.064, 0.042, 16), goldMat);
  chestBtn.rotation.x = Math.PI / 2;
  chestBtn.position.set(0.48, 3.66, 0.52);
  chestBtn.castShadow = true;
  g.add(chestBtn);

  // Subtle jacket bottom hem overhang
  const hem = new THREE.Mesh(makeBeveledBox(2.04, 0.13, 1.08, 0.04), shadeMat);
  hem.position.set(0, 2.04, 0);
  hem.castShadow = true;
  hem.receiveShadow = true;
  g.add(hem);

  // Small black belt loops peeking cleanly along bottom waistband front
  for (const lx of [-0.74, -0.34, 0.34, 0.74]) {
    const loop = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.10, 0.05), loopMat);
    loop.position.set(lx, 1.98, 0.535);
    g.add(loop);
  }

  // White front waist drawstring knot + two drooping pointed sash ends over the baggy pants
  const knot = new THREE.Mesh(new THREE.SphereGeometry(0.072, 12, 8), sashMat);
  knot.position.set(0.0, 1.98, 0.555);
  knot.castShadow = true;
  g.add(knot);

  for (const sx of [-1, 1]) {
    const tie = new THREE.Mesh(new THREE.ConeGeometry(0.066, 0.58, 10), sashMat);
    tie.position.set(sx * 0.10, 1.69, 0.565);
    tie.rotation.set(-0.08, 0, sx * 0.16 + Math.PI);
    tie.scale.set(1.0, 1.0, 0.45);
    tie.castShadow = true;
    g.add(tie);
  }

  return g;
}

/** Chunkier rounded sleeve cuff rim + shaped beveled tan hand peeking cleanly underneath (local shoulder pivot coords). */
export function buildArmDetails(sx: number): THREE.Group {
  const g = new THREE.Group();
  const cuffMat = new THREE.MeshStandardMaterial({ color: "#e6edf4", roughness: 0.76, metalness: 0 });
  const skinMat = new THREE.MeshStandardMaterial({ color: "#d99d72", roughness: 0.72, metalness: 0 });
  const ax = sx * 0.59; // slight outward offset creating clear rounded shoulder cleft beside torso!

  // Softly domed, rounded chunky upper shoulder cap sitting slightly below torso shoulder line
  const shoulderCap = new THREE.Mesh(
    makeBeveledBox(1.04, 0.24, 1.04, 0.115),
    new THREE.MeshStandardMaterial({ color: "#f2f4f8", roughness: 0.76 }),
  );
  shoulderCap.position.set(ax, -0.15, 0);
  shoulderCap.castShadow = true;
  shoulderCap.receiveShadow = true;
  g.add(shoulderCap);

  // Subtle recessed dark-cool shadow crease strip along inner arm top seam
  const seamMat = new THREE.MeshStandardMaterial({ color: "#c3cdd9", roughness: 0.85, metalness: 0 });
  const seam = new THREE.Mesh(new THREE.BoxGeometry(0.05, 1.62, 0.98), seamMat);
  seam.position.set(sx * 0.045, -0.96, 0);
  g.add(seam);

  // Rolled cuff rim around wrist
  const cuff = new THREE.Mesh(makeBeveledBox(1.09, 0.12, 1.09, 0.045), cuffMat);
  cuff.position.set(ax, -1.72, 0);
  cuff.castShadow = true;
  cuff.receiveShadow = true;
  g.add(cuff);

  // Shaped beveled tan hand peeking slightly narrower beneath cuff (matches zoom_jacket_hands.png)
  const hand = new THREE.Mesh(makeBeveledBox(0.94, 0.28, 0.88, 0.058), skinMat);
  hand.position.set(ax, -1.91, 0.01);
  hand.castShadow = true;
  hand.receiveShadow = true;
  g.add(hand);

  return g;
}

/** Smooth single-piece flared baggy trouser shell + chunky rounded white sneaker toe cap (local hip pivot coords). */
export function buildLegDetails(sx: number): THREE.Group {
  const g = new THREE.Group();
  const pantMat = new THREE.MeshStandardMaterial({ color: "#1f2330", roughness: 0.88, metalness: 0.02 });
  const shoeMat = new THREE.MeshStandardMaterial({ color: HERO_COLORS.shoeWhite, roughness: 0.62, metalness: 0.02 });
  const soleMat = new THREE.MeshStandardMaterial({ color: "#c9ced8", roughness: 0.78, metalness: 0 });

  // Single smooth flared baggy leg shell (gentle swell down to bunched ankle cuff, no harsh step!)
  const bagGeo = new THREE.BoxGeometry(1.06, 1.76, 1.08, 4, 10, 4);
  const pos = bagGeo.getAttribute("position");
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const s = (0.88 - y) / 1.76; // 0 = hip top, 1 = ankle cuff
    // Soft baggy flare swelling outward toward lower calf, gently tapering right at sneaker collar
    const flare = 1.0 + 0.14 * Math.sin(s * Math.PI * 0.85) + 0.06 * s;
    const round = 0.95 + 0.05 * Math.cos(Math.min(1, Math.hypot(x / 0.53, z / 0.54)));
    pos.setXYZ(i, x * flare * round + sx * 0.04 * s, y, z * (0.98 + 0.12 * Math.sin(s * Math.PI * 0.85)));
  }
  bagGeo.computeVertexNormals();
  const bag = new THREE.Mesh(bagGeo, pantMat);
  bag.position.set(sx * 0.02, -0.88, 0.01);
  bag.castShadow = true;
  bag.receiveShadow = true;
  g.add(bag);

  // Chunky white sneaker base extending slightly forward (+Z)
  const shoe = new THREE.Mesh(makeBeveledBox(1.02, 0.25, 1.24, 0.055), shoeMat);
  shoe.position.set(sx * 0.03, -1.875, 0.07);
  shoe.castShadow = true;
  shoe.receiveShadow = true;
  g.add(shoe);

  // Rounded front toe bumper
  const toe = new THREE.Mesh(new THREE.SphereGeometry(0.49, 18, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), shoeMat);
  toe.scale.set(1.02, 0.50, 0.48);
  toe.position.set(sx * 0.03, -2.0, 0.62);
  toe.castShadow = true;
  g.add(toe);

  // Crisp light-grey rubber sole rim
  const sole = new THREE.Mesh(new THREE.BoxGeometry(1.04, 0.07, 1.26), soleMat);
  sole.position.set(sx * 0.03, -1.968, 0.07);
  sole.receiveShadow = true;
  g.add(sole);

  return g;
}
