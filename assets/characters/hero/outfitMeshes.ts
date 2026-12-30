// Sculpted 3D body garment relief meshes attached to the engine's existing skeleton pivots
// so collars, gold buttons, jacket hem, drawstring sash, chunky rounded puffy sleeves, shaped tan
// hands, flared baggy black pants, and chunky white shoes animate cleanly with every pose.
import * as THREE from "three";
import { HERO_COLORS } from "./heroDef";

/** Softly rounded/beveled box geometry for chunky Roblox-style limbs, torso caps, and sneakers. */
export function makeBeveledBox(w: number, h: number, d: number, bevel = 0.06, segs = 2): THREE.BufferGeometry {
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
    depth: Math.max(0.01, h - bevel * 2),
    bevelEnabled: true,
    bevelThickness: bevel,
    bevelSize: bevel * 0.72,
    bevelSegments: segs,
    curveSegments: 8,
  });
  geo.center();
  geo.rotateX(Math.PI / 2);
  return geo;
}

/** Smooth puffy rounded-corner sleeve geometry (slight forearm swell + rounded shoulder separation!). */
export function makeRoundedSleeveGeo(w = 1.08, h = 1.68, d = 1.06): THREE.BufferGeometry {
  const geo = new THREE.BoxGeometry(w, h, d, 6, 12, 6);
  const pos = geo.getAttribute("position");
  const hw = w * 0.5;
  const hh = h * 0.5;
  const hd = d * 0.5;
  for (let i = 0; i < pos.count; i++) {
    let x = pos.getX(i);
    let y = pos.getY(i);
    let z = pos.getZ(i);
    const v = (hh - y) / h; // 0 = top shoulder cap, 1 = wrist cuff

    // Gentle puffy sleeve swell peaking around mid-forearm/elbow (matches avatar_front/side!)
    const puff = 0.98 + 0.10 * Math.sin(Math.pow(v, 0.85) * Math.PI * 0.92);
    // Gentle rounded top shoulder dome (keeps chunky Roblox shoulder silhouette, no bottle-cap slant!)
    const topDome = v < 0.12 ? 0.93 + 0.07 * Math.sin((v / 0.12) * Math.PI * 0.5) : 1.0;

    // Softly round rectangular corners in XZ
    const nx = x / hw;
    const nz = z / hd;
    const corner = Math.max(Math.abs(nx), Math.abs(nz));
    const rad = Math.hypot(nx, nz);
    if (rad > 0.01) {
      const roundBlend = 0.22; // rounded blocky feel, not cylindrical!
      const s = (1 - roundBlend) + roundBlend * (corner / rad);
      x *= s;
      z *= s;
    }

    pos.setXYZ(i, x * puff * topDome, y, z * puff * topDome);
  }
  geo.computeVertexNormals();
  return geo;
}

/** Gold buttons, loose jacket hem overhang, white waistband & flat drawstring sash (collar removed; flat clean torso top). */
export function buildTorsoDetails(): THREE.Group {
  const g = new THREE.Group();
  const shadeMat = new THREE.MeshStandardMaterial({ color: "#d5e0ec", roughness: 0.80, metalness: 0 });
  const goldMat = new THREE.MeshStandardMaterial({ color: HERO_COLORS.buttonGold, roughness: 0.28, metalness: 0.78 });
  const sashMat = new THREE.MeshStandardMaterial({ color: "#eef2f8", roughness: 0.80, metalness: 0 });
  const loopMat = new THREE.MeshStandardMaterial({ color: "#171a22", roughness: 0.84, metalness: 0 });

  // Small gold upper button seated flush against the flat jacket front (char L front, +X)
  const collarBtn = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.026, 12), goldMat);
  collarBtn.rotation.x = Math.PI / 2;
  collarBtn.position.set(0.24, 3.91, 0.530);
  g.add(collarBtn);

  // Raised 3D gold chest button on overlapping side-closing flap (viewer right = +X)
  const chestBtn = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.064, 0.044, 16), goldMat);
  chestBtn.rotation.x = Math.PI / 2;
  chestBtn.position.set(0.49, 3.66, 0.535);
  chestBtn.castShadow = true;
  g.add(chestBtn);

  // Loose slightly flared jacket bottom hem overhang resting naturally over baggy pants
  const hem = new THREE.Mesh(makeBeveledBox(2.08, 0.15, 1.12, 0.055), shadeMat);
  hem.position.set(0, 2.02, 0);
  hem.castShadow = true;
  hem.receiveShadow = true;
  g.add(hem);

  // Small black belt loops peeking cleanly beneath bottom edge of jacket hem
  for (const lx of [-0.72, -0.34, 0.34, 0.72]) {
    const loop = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.11, 0.045), loopMat);
    loop.position.set(lx, 1.92, 0.558);
    g.add(loop);
  }

  // White front waist drawstring knot + two flat drooping tapered sash ribbons (no stiff cone spikes!)
  const knot = new THREE.Mesh(new THREE.SphereGeometry(0.072, 12, 8), sashMat);
  knot.scale.set(1.15, 0.9, 0.72);
  knot.position.set(0.0, 1.94, 0.578);
  knot.castShadow = true;
  g.add(knot);

  const ribbonShape = new THREE.Shape();
  ribbonShape.moveTo(-0.045, 0);
  ribbonShape.quadraticCurveTo(-0.058, -0.28, -0.028, -0.58);
  ribbonShape.lineTo(0.0, -0.64);
  ribbonShape.lineTo(0.032, -0.56);
  ribbonShape.quadraticCurveTo(0.052, -0.28, 0.042, 0);
  ribbonShape.closePath();
  const ribbonGeo = new THREE.ExtrudeGeometry(ribbonShape, { depth: 0.024, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelSegments: 1 });
  for (const sx of [-1, 1]) {
    const tie = new THREE.Mesh(ribbonGeo, sashMat);
    tie.position.set(sx * 0.04, 1.93, 0.572);
    tie.rotation.set(-0.05, sx * 0.10, sx * 0.18);
    tie.castShadow = true;
    g.add(tie);
  }

  return g;
}

/** Chunkier rounded sleeve cuff rim + shaped beveled tan forearm/hand peeking cleanly underneath. */
export function buildArmDetails(sx: number): THREE.Group {
  const g = new THREE.Group();
  const cuffMat = new THREE.MeshStandardMaterial({ color: "#e4ecf4", roughness: 0.78, metalness: 0 });
  const skinMat = new THREE.MeshStandardMaterial({ color: "#d99f74", roughness: 0.74, metalness: 0 });
  const ax = sx * 0.58; // clean distinct gap separating chunky rounded arm from torso!

  // Softly rolled puffy cuff rim hugging wrist
  const cuff = new THREE.Mesh(makeBeveledBox(1.14, 0.14, 1.12, 0.055), cuffMat);
  cuff.position.set(ax, -1.66, 0.0);
  cuff.castShadow = true;
  cuff.receiveShadow = true;
  g.add(cuff);

  // Subtle dark-cool cuff underside rim shadow
  const wristShade = new THREE.Mesh(
    makeBeveledBox(0.95, 0.06, 0.92, 0.02),
    new THREE.MeshStandardMaterial({ color: "#b6805a", roughness: 0.78 }),
  );
  wristShade.position.set(ax, -1.73, 0.0);
  g.add(wristShade);

  // Shaped chunky beveled tan hand (wider/taller matching avatar_front & side references!)
  const hand = new THREE.Mesh(makeBeveledBox(0.98, 0.34, 0.92, 0.072), skinMat);
  hand.position.set(ax, -1.89, 0.01);
  hand.castShadow = true;
  hand.receiveShadow = true;
  g.add(hand);

  return g;
}

/** Flared baggy black trouser shell with sculpted folds + chunky rounded white sneakers with rubber soles. */
export function buildLegDetails(sx: number): THREE.Group {
  const g = new THREE.Group();
  const shoeMat = new THREE.MeshStandardMaterial({ color: HERO_COLORS.shoeWhite, roughness: 0.62, metalness: 0.02 });
  const soleMat = new THREE.MeshStandardMaterial({ color: "#c4cbd6", roughness: 0.78, metalness: 0 });
  const seamMat = new THREE.MeshStandardMaterial({ color: "#aeb6c4", roughness: 0.76, metalness: 0 });

  // Chunky white sneaker base extending neatly forward (+Z), feet resting solidly at y = -2.0 (world y = 0!)
  const shoe = new THREE.Mesh(makeBeveledBox(1.06, 0.27, 1.28, 0.06), shoeMat);
  shoe.position.set(sx * 0.03, -1.865, 0.08);
  shoe.castShadow = true;
  shoe.receiveShadow = true;
  g.add(shoe);

  // Smooth rounded front toe bumper
  const toe = new THREE.Mesh(new THREE.SphereGeometry(0.51, 20, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), shoeMat);
  toe.scale.set(1.02, 0.50, 0.48);
  toe.position.set(sx * 0.03, -1.985, 0.64);
  toe.castShadow = true;
  g.add(toe);

  // Distinct light-grey rubber sole rim sitting flush on floor y = -2.0
  const sole = new THREE.Mesh(makeBeveledBox(1.09, 0.085, 1.32, 0.025, 1), soleMat);
  sole.position.set(sx * 0.03, -1.958, 0.085);
  sole.receiveShadow = true;
  g.add(sole);

  // Subtle sneaker upper tongue & toe-cap ridge line matching avatar_front.jpg
  const seam = new THREE.Mesh(new THREE.BoxGeometry(0.76, 0.022, 0.03), seamMat);
  seam.position.set(sx * 0.03, -1.815, 0.725);
  g.add(seam);

  return g;
}

/** Sculpted flared baggy trouser BufferGeometry with soft rounded corners & hip-to-calf flare. */
export function makeBaggyLegGeo(sx: number): THREE.BufferGeometry {
  const geo = new THREE.BoxGeometry(1.08, 1.78, 1.10, 6, 12, 6);
  const pos = geo.getAttribute("position");
  const hw = 0.54;
  const hh = 0.89;
  const hd = 0.55;
  for (let i = 0; i < pos.count; i++) {
    let x = pos.getX(i);
    const y = pos.getY(i);
    let z = pos.getZ(i);
    const s = (hh - y) / 1.78; // 0 = hip top, 1 = ankle cuff above sneaker

    // Tuck upper hip edge subtly inside jacket hem overhang so walk swing shows no sharp corner lip
    const hipTuck = s < 0.12 ? 0.90 + 0.10 * (s / 0.12) : 1.0;

    // Baggy outward flare peaking softly around lower thigh/calf, bunching slightly at ankle cuff
    const flare = 0.98 + 0.17 * Math.sin(s * Math.PI * 0.86) + 0.07 * s;
    const zFlare = 0.98 + 0.14 * Math.sin(s * Math.PI * 0.84) + 0.03 * s;

    // Gentle fabric fold wave right around knee height (s ≈ 0.52..0.72)
    const kneeWave = 1.0 + 0.035 * Math.sin(s * Math.PI * 3.2);

    // Round rectangular corners gently so baggy legs read full and soft
    const nx = x / hw;
    const nz = z / hd;
    const corner = Math.max(Math.abs(nx), Math.abs(nz));
    const rad = Math.hypot(nx, nz);
    if (rad > 0.01) {
      const roundBlend = 0.22;
      const sc = (1 - roundBlend) + roundBlend * (corner / rad);
      x *= sc;
      z *= sc;
    }

    pos.setXYZ(i, x * flare * kneeWave * hipTuck + sx * 0.045 * s, y, z * zFlare * kneeWave * hipTuck);
  }
  geo.computeVertexNormals();
  return geo;
}
