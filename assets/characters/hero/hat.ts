// Hero's white wide-brim masquerade hat — rebuilt from scratch using custom multi-station
// control-point lofted BufferGeometry traced from avatar_head_views.png (front, side_left, side_right, back).
// - NO spheres, discs, or cylinders for crown or brim.
// - Slant, creases, low height, and uneven wavy thick folded brim are baked directly into the
//   traced 8-station control-point loops (head local coordinates: feet=0, facing +Z, +X=char L, -X=char R).
// - All approved accessories (mask, gathered bow & brooch & ruffled ribbon tails, radial medallion,
//   buckle clasp, bead chains, 3-hole heart charm, 3 compact broad leaf sprigs) are re-attached
//   directly onto the new custom crown/brim surface evaluators.
import * as THREE from "three";
import { HERO_COLORS } from "./heroDef";
import { heroBowTailTexture, heroCrownTexture, heroHatTexture, heroMedallionTexture } from "./textures";

type Ctrl4 = [number, number, number, number]; // [x, y, z, extra] (extra = halfThick for brim)
const BAND_OFFSET = 0.015;

/** Merge compatible BufferGeometries (position/normal/uv, indexed or non-indexed) into one fast mesh. */
function mergeStaticGeos(geos: THREE.BufferGeometry[]): THREE.BufferGeometry {
  const normalized = geos.map((src) => {
    const g = src.index ? src.toNonIndexed() : src.clone();
    if (!g.getAttribute("normal")) g.computeVertexNormals();
    if (!g.getAttribute("uv")) {
      g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(g.getAttribute("position").count * 2), 2));
    }
    return g;
  });
  let total = 0;
  for (const g of normalized) total += g.getAttribute("position").count;
  const positions = new Float32Array(total * 3);
  const normals = new Float32Array(total * 3);
  const uvs = new Float32Array(total * 2);
  let off = 0;
  for (const g of normalized) {
    const p = g.getAttribute("position");
    const n = g.getAttribute("normal");
    const u = g.getAttribute("uv");
    positions.set(p.array as Float32Array, off * 3);
    normals.set(n.array as Float32Array, off * 3);
    uvs.set(u.array as Float32Array, off * 2);
    off += p.count;
    g.dispose();
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  out.setAttribute("normal", new THREE.BufferAttribute(normals, 3));
  out.setAttribute("uv", new THREE.BufferAttribute(uvs, 2));
  return out;
}

/** Smooth periodic Catmull-Rom interpolation across a closed ring of control points. */
function samplePeriodicRing(ring: Ctrl4[], theta: number): Ctrl4 {
  const n = ring.length;
  const norm = (((theta / (Math.PI * 2)) % 1) + 1) % 1;
  const f = norm * n;
  const i1 = Math.floor(f) % n;
  const t = f - Math.floor(f);
  const i0 = (i1 - 1 + n) % n;
  const i2 = (i1 + 1) % n;
  const i3 = (i1 + 2) % n;

  const p0 = ring[i0];
  const p1 = ring[i1];
  const p2 = ring[i2];
  const p3 = ring[i3];

  const t2 = t * t;
  const t3 = t2 * t;
  const out: Ctrl4 = [0, 0, 0, 0];
  for (let k = 0; k < 4; k++) {
    out[k] =
      0.5 *
      (2 * p1[k] +
        (-p0[k] + p2[k]) * t +
        (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
        (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3);
  }
  return out;
}

/** Smooth non-periodic Catmull-Rom across vertical crown stations (v in [0..1]). */
function sampleOpenStations(pts: [number, number, number][], v: number): THREE.Vector3 {
  const n = pts.length;
  const clamped = Math.max(0, Math.min(1, v));
  const f = clamped * (n - 1);
  const i1 = Math.min(n - 2, Math.floor(f));
  const t = f - i1;
  const p0 = pts[Math.max(0, i1 - 1)];
  const p1 = pts[i1];
  const p2 = pts[i1 + 1];
  const p3 = pts[Math.min(n - 1, i1 + 2)];
  const t2 = t * t;
  const t3 = t2 * t;
  const interp = (k: number) =>
    0.5 *
    (2 * p1[k] +
      (-p0[k] + p2[k]) * t +
      (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
      (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3);
  return new THREE.Vector3(interp(0), interp(1), interp(2));
}

// ============================================================================================
// 1. TRACED CONTROL POINTS (8 stations around theta = 0,45,90,135,180,225,270,315°)
//    theta: 0 = +X (char L / viewer R), 90 = +Z (front), 180 = -X (char R / viewer L), 270 = -Z (back)
// ============================================================================================

/** Inner brim ring where the custom brim meets the slanted crown base (extra = halfThick). */
const BRIM_INNER_RING: Ctrl4[] = [
  [0.79, 1.32, 0.00, 0.072],   // 0°  (+X, char L / higher side)
  [0.58, 1.24, 0.58, 0.072],   // 45° (+X,+Z, front-L under bow)
  [0.00, 1.15, 0.78, 0.070],   // 90° (+Z, front)
  [-0.60, 1.06, 0.58, 0.070],  // 135° (-X,+Z, front-R under mask)
  [-0.80, 1.04, 0.00, 0.072],  // 180° (-X, char R / lower side)
  [-0.60, 1.12, -0.58, 0.076], // 225° (-X,-Z, back-R)
  [0.00, 1.20, -0.79, 0.078],  // 270° (-Z, back)
  [0.58, 1.28, -0.58, 0.074],  // 315° (+X,-Z, back-L)
];

/** Mid brim curve control ring (shapes the organic fold/droop instead of a linear cone!). */
const BRIM_MID_RING: Ctrl4[] = [
  [1.15, 1.28, 0.02, 0.062],    // 0°  (+X, gentle dip before slight upturned right tip)
  [0.92, 1.18, 0.84, 0.060],    // 45° (soft shelf supporting bow ruffles)
  [0.02, 1.05, 1.16, 0.062],    // 90° (slight forward arch above bangs)
  [-0.90, 0.86, 0.90, 0.064],   // 135° (drooping front-left curve)
  [-1.18, 0.92, 0.04, 0.066],   // 180° (low outer curve on char R)
  [-0.96, 1.18, -0.88, 0.070],  // 225° (rising up toward back-right arch)
  [-0.02, 1.28, -1.18, 0.072],  // 270° (thick curved back arch)
  [0.90, 1.24, -0.84, 0.066],   // 315° (curving gently down-left in back view)
];

/** Outer brim lip control ring traced from front_grid, side_left_grid, side_right_grid, back_grid. */
const BRIM_OUTER_RING: Ctrl4[] = [
  [1.46, 1.40, 0.04, 0.046],    // 0°  (+X, shorter upturned right tip in front_grid)
  [1.22, 1.22, 1.02, 0.046],    // 45° (wavy outer corner past bow tail)
  [0.04, 1.00, 1.44, 0.050],    // 90° (front edge drooping slightly over brow)
  [-1.14, 0.72, 1.16, 0.052],   // 135° (lowest drooping charm corner in front_grid)
  [-1.50, 0.84, 0.06, 0.054],   // 180° (wide lower edge on char R)
  [-1.28, 1.20, -1.14, 0.062],  // 225° (tall sweeping right arch in back_grid!)
  [-0.04, 1.32, -1.48, 0.064],  // 270° (high thick curved back lip in side views!)
  [1.20, 1.18, -1.06, 0.054],   // 315° (shorter rear-left wing in back_grid)
];

/**
 * Crown loft stations (base -> band top -> lower creased wall -> upper sloped wall -> shoulder -> flat top rim).
 * Each ring stores [x, y, z, 0] traced from front_grid, side_right_grid, side_left_grid, back_grid.
 */
const CROWN_RINGS: Ctrl4[][] = [
  // Station 0: base seam tucked snugly into brim inner ring
  [
    [0.77, 1.29, 0.00, 0],
    [0.57, 1.21, 0.56, 0],
    [0.00, 1.12, 0.76, 0],
    [-0.58, 1.03, 0.56, 0],
    [-0.78, 1.01, 0.00, 0],
    [-0.58, 1.09, -0.56, 0],
    [0.00, 1.17, -0.77, 0],
    [0.57, 1.25, -0.56, 0],
  ],
  // Station 1: top of narrow satin red band (~0.13 above base)
  [
    [0.75, 1.43, 0.00, 0],
    [0.56, 1.35, 0.55, 0],
    [0.00, 1.25, 0.74, 0],
    [-0.56, 1.15, 0.55, 0],
    [-0.76, 1.13, 0.00, 0],
    [-0.56, 1.22, -0.55, 0],
    [0.00, 1.31, -0.75, 0],
    [0.56, 1.39, -0.55, 0],
  ],
  // Station 2: lower creased wall (notice slight inward pinch at front-corners!)
  [
    [0.71, 1.62, -0.01, 0],
    [0.51, 1.56, 0.50, 0],
    [0.00, 1.45, 0.69, 0],
    [-0.52, 1.34, 0.50, 0],
    [-0.71, 1.32, -0.01, 0],
    [-0.53, 1.42, -0.52, 0],
    [0.00, 1.51, -0.72, 0],
    [0.54, 1.58, -0.52, 0],
  ],
  // Station 3: upper slanted wall (leaning gently toward +X char L / slightly back)
  [
    [0.64, 1.82, -0.03, 0],
    [0.44, 1.78, 0.43, 0],
    [0.02, 1.67, 0.61, 0],
    [-0.45, 1.55, 0.42, 0],
    [-0.63, 1.52, -0.03, 0],
    [-0.47, 1.62, -0.47, 0],
    [0.02, 1.71, -0.66, 0],
    [0.49, 1.79, -0.47, 0],
  ],
  // Station 4: sculpted fedora shoulder ridge (asymmetric peak on char L / viewer R!)
  [
    [0.54, 1.94, -0.04, 0],
    [0.37, 1.90, 0.36, 0],
    [0.06, 1.82, 0.51, 0],
    [-0.36, 1.68, 0.35, 0],
    [-0.52, 1.64, -0.04, 0],
    [-0.38, 1.73, -0.39, 0],
    [0.04, 1.82, -0.55, 0],
    [0.41, 1.90, -0.39, 0],
  ],
  // Station 5: flat creased top deck inner rim
  [
    [0.24, 1.97, -0.04, 0],
    [0.18, 1.94, 0.16, 0],
    [0.06, 1.86, 0.22, 0],
    [-0.14, 1.79, 0.15, 0],
    [-0.22, 1.78, -0.04, 0],
    [-0.15, 1.82, -0.18, 0],
    [0.04, 1.87, -0.24, 0],
    [0.19, 1.93, -0.18, 0],
  ],
];

// Single shared apex point for closing the custom crown top cleanly (zero step/seam!)
const CROWN_APEX = new THREE.Vector3(0.03, 1.86, -0.04);

/** Evaluate a point on the custom lofted crown surface at (theta, v in [0..1]) plus optional outward normal offset. */
function evalCrown(theta: number, v: number, normalOffset = 0): THREE.Vector3 {
  const stations: [number, number, number][] = CROWN_RINGS.map((ring) => {
    const s = samplePeriodicRing(ring, theta);
    return [s[0], s[1], s[2]];
  });
  stations.push([CROWN_APEX.x, CROWN_APEX.y, CROWN_APEX.z]);
  const p = sampleOpenStations(stations, v);
  if (normalOffset === 0) return p;
  const n = evalCrownNormal(theta, v);
  return p.addScaledVector(n, normalOffset);
}

/** Outward unit normal on the custom lofted crown surface. */
function evalCrownNormal(theta: number, v: number): THREE.Vector3 {
  const epsT = 0.02;
  const epsV = 0.02;
  const p = evalCrown(theta, v, 0);
  const pT = evalCrown(theta + epsT, v, 0);
  const v2 = Math.min(0.985, v + epsV);
  const pV = evalCrown(theta, v2, 0);
  const tT = pT.sub(p);
  const tV = pV.sub(p);
  const n = new THREE.Vector3().crossVectors(tV, tT);
  if (n.lengthSq() < 1e-8) return new THREE.Vector3(0, 1, 0);
  return n.normalize();
}

/** Evaluate centerline (x, y, z) and halfThickness on the custom lofted brim at (theta, s in [0..1]). */
function evalBrimSample(theta: number, s: number): { pos: THREE.Vector3; halfThick: number } {
  const p0 = samplePeriodicRing(BRIM_INNER_RING, theta);
  const p1 = samplePeriodicRing(BRIM_MID_RING, theta);
  const p2 = samplePeriodicRing(BRIM_OUTER_RING, theta);
  // Quadratic Lagrange/Bezier-style curve cleanly passing through inner -> mid -> outer control rings
  const u = Math.max(0, Math.min(1, s));
  const c0 = (1 - u) * (1 - 2 * u);
  const c1 = 4 * u * (1 - u);
  const c2 = u * (2 * u - 1);
  // Tiny subtle hand-sculpted outer ripple near lip for thick uneven folded fabric look
  const wave = 0.022 * Math.sin(4 * theta + 0.7) * Math.pow(u, 1.8);
  const pos = new THREE.Vector3(
    c0 * p0[0] + c1 * p1[0] + c2 * p2[0],
    c0 * p0[1] + c1 * p1[1] + c2 * p2[1] + wave,
    c0 * p0[2] + c1 * p1[2] + c2 * p2[2],
  );
  const halfThick = c0 * p0[3] + c1 * p1[3] + c2 * p2[3];
  return { pos, halfThick };
}

/** Exact top surface of the custom lofted brim at (theta, s), plus optional lift. */
function evalBrimTop(theta: number, s: number, lift = 0): THREE.Vector3 {
  const { pos, halfThick } = evalBrimSample(theta, s);
  pos.y += halfThick + lift;
  return pos;
}

// ============================================================================================
// 2. CUSTOM LOFTED MESHES (zero spheres, discs, or cylinders!)
// ============================================================================================

function makeCustomCrownMesh(): THREE.BufferGeometry {
  const radSegs = 64;
  const vSegs = 26;
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];

  for (let iv = 0; iv <= vSegs; iv++) {
    const v = iv / vSegs;
    for (let ia = 0; ia <= radSegs; ia++) {
      const theta = (ia / radSegs) * Math.PI * 2;
      const p = evalCrown(theta, v, 0);
      positions.push(p.x, p.y, p.z);
      uvs.push(ia / radSegs, v);
    }
  }
  const stride = radSegs + 1;
  for (let iv = 0; iv < vSegs; iv++) {
    for (let ia = 0; ia < radSegs; ia++) {
      const a = iv * stride + ia;
      const b = a + 1;
      const c = a + stride;
      const d = c + 1;
      indices.push(a, c, b, b, c, d);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

function makeCustomBrimSurface(side: 1 | -1): THREE.BufferGeometry {
  const radSegs = 72;
  const sSegs = 16;
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];

  for (let is = 0; is <= sSegs; is++) {
    const s = is / sSegs;
    for (let ia = 0; ia <= radSegs; ia++) {
      const theta = (ia / radSegs) * Math.PI * 2;
      const { pos, halfThick } = evalBrimSample(theta, s);
      positions.push(pos.x, pos.y + halfThick * side, pos.z);
      uvs.push(ia / radSegs, s);
    }
  }
  const stride = radSegs + 1;
  for (let is = 0; is < sSegs; is++) {
    for (let ia = 0; ia < radSegs; ia++) {
      const a = is * stride + ia;
      const b = a + 1;
      const c = a + stride;
      const d = c + 1;
      if (side === 1) indices.push(a, b, c, b, d, c);
      else indices.push(a, c, b, b, c, d);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

function makeCustomBrimLip(): THREE.BufferGeometry {
  const radSegs = 72;
  const arcSegs = 6;
  const bulge = 0.036;
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];

  for (let ip = 0; ip <= arcSegs; ip++) {
    const phi = (ip / arcSegs) * Math.PI - Math.PI * 0.5;
    for (let ia = 0; ia <= radSegs; ia++) {
      const theta = (ia / radSegs) * Math.PI * 2;
      const { pos, halfThick } = evalBrimSample(theta, 1.0);
      const len = Math.hypot(pos.x, pos.z) || 1;
      const dr = Math.cos(phi) * bulge;
      const dy = Math.sin(phi) * halfThick;
      positions.push(pos.x + (pos.x / len) * dr, pos.y + dy, pos.z + (pos.z / len) * dr);
      uvs.push(ia / radSegs, ip / arcSegs);
    }
  }
  const stride = radSegs + 1;
  for (let ip = 0; ip < arcSegs; ip++) {
    for (let ia = 0; ia < radSegs; ia++) {
      const a = ip * stride + ia;
      const b = a + 1;
      const c = a + stride;
      const d = c + 1;
      indices.push(a, c, b, b, c, d);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

/** Narrow satin dark-red band conformed directly to the custom crown base seam. */
function makeCustomBandMesh(): THREE.BufferGeometry {
  const radSegs = 64;
  const vSegs = 6;
  const v0 = 0.0;
  const v1 = 0.19;
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];

  for (let iv = 0; iv <= vSegs; iv++) {
    const t = iv / vSegs;
    const v = v0 + (v1 - v0) * t;
    for (let ia = 0; ia <= radSegs; ia++) {
      const theta = (ia / radSegs) * Math.PI * 2;
      const p = evalCrown(theta, v, BAND_OFFSET);
      positions.push(p.x, p.y - (1 - t) * 0.015, p.z);
      uvs.push(ia / radSegs, t);
    }
  }
  const stride = radSegs + 1;
  for (let iv = 0; iv < vSegs; iv++) {
    for (let ia = 0; ia < radSegs; ia++) {
      const a = iv * stride + ia;
      const b = a + 1;
      const c = a + stride;
      const d = c + 1;
      indices.push(a, c, b, b, c, d);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

// ============================================================================================
// 3. APPROVED HAT ACCESSORIES (re-attached directly onto the new custom crown & brim surfaces)
// ============================================================================================

function subdivideXY(src: THREE.BufferGeometry, maxEdge = 0.055, maxDepth = 5): THREE.BufferGeometry {
  const nonIdx = src.index ? src.toNonIndexed() : src.clone();
  const posAttr = nonIdx.getAttribute("position");
  const out: number[] = [];

  const splitTri = (
    ax: number, ay: number, az: number,
    bx: number, by: number, bz: number,
    cx: number, cy: number, cz: number,
    depth: number,
  ) => {
    const dAB = Math.hypot(bx - ax, by - ay);
    const dBC = Math.hypot(cx - bx, cy - by);
    const dCA = Math.hypot(ax - cx, ay - cy);
    const longest = Math.max(dAB, dBC, dCA);
    if (depth <= 0 || longest <= maxEdge) {
      out.push(ax, ay, az, bx, by, bz, cx, cy, cz);
      return;
    }
    if (dAB >= dBC && dAB >= dCA) {
      const mx = (ax + bx) * 0.5, my = (ay + by) * 0.5, mz = (az + bz) * 0.5;
      splitTri(ax, ay, az, mx, my, mz, cx, cy, cz, depth - 1);
      splitTri(mx, my, mz, bx, by, bz, cx, cy, cz, depth - 1);
    } else if (dBC >= dCA) {
      const mx = (bx + cx) * 0.5, my = (by + cy) * 0.5, mz = (bz + cz) * 0.5;
      splitTri(ax, ay, az, bx, by, bz, mx, my, mz, depth - 1);
      splitTri(ax, ay, az, mx, my, mz, cx, cy, cz, depth - 1);
    } else {
      const mx = (cx + ax) * 0.5, my = (cy + ay) * 0.5, mz = (cz + az) * 0.5;
      splitTri(ax, ay, az, bx, by, bz, mx, my, mz, depth - 1);
      splitTri(mx, my, mz, bx, by, bz, cx, cy, cz, depth - 1);
    }
  };

  for (let i = 0; i < posAttr.count; i += 3) {
    splitTri(
      posAttr.getX(i), posAttr.getY(i), posAttr.getZ(i),
      posAttr.getX(i + 1), posAttr.getY(i + 1), posAttr.getZ(i + 1),
      posAttr.getX(i + 2), posAttr.getY(i + 2), posAttr.getZ(i + 2),
      maxDepth,
    );
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(out, 3));
  return geo;
}

function projectOntoCrown(
  src: THREE.BufferGeometry,
  thetaCenter: number,
  vCenter: number,
  baseLift: number,
  tiltRad: number,
  vScale = 0.68,
): THREE.BufferGeometry {
  const geo = subdivideXY(src, 0.055, 5);
  const pos = geo.getAttribute("position");
  const cosT = Math.cos(tiltRad);
  const sinT = Math.sin(tiltRad);
  for (let i = 0; i < pos.count; i++) {
    const x0 = pos.getX(i);
    const y0 = pos.getY(i);
    const z0 = pos.getZ(i);
    const rx = x0 * cosT - y0 * sinT;
    const ry = x0 * sinT + y0 * cosT;
    const theta = thetaCenter - rx / 0.80;
    const v = Math.min(0.90, Math.max(0.03, vCenter + ry / vScale));
    const p = evalCrown(theta, v, BAND_OFFSET + baseLift + z0);
    pos.setXYZ(i, p.x, p.y, p.z);
  }
  geo.computeVertexNormals();
  return geo;
}

/** Approved masquerade mask re-projected flush onto the crown front (10% smaller than 0.80, lowered, angle matched, grey eyes). */
function buildMask(): THREE.Group {
  const g = new THREE.Group();
  const thetaC = 1.92;
  const vC = 0.22;          // moved lower as circled in screenshot
  const tilt = 0.04;        // gentler angle matching reference crown/brim slant!
  const MASK_SCALE = 0.72;  // ~10% smaller than previous 0.80
  const S = (v: number) => v * MASK_SCALE;

  const makeMaskShape = (pad = 0) => {
    const s = new THREE.Shape();
    s.moveTo(S(-0.45 - pad), S(0.13 + pad));
    s.lineTo(S(0.49 + pad), S(0.21 + pad));
    s.lineTo(S(0.42 + pad), S(-0.04 - pad * 0.5));
    s.lineTo(S(0.24 + pad * 0.35), S(-0.10 - pad));
    s.lineTo(S(0.06), S(-0.085 - pad * 0.7));
    s.lineTo(0, S(-0.065 - pad * 0.6));
    s.lineTo(S(-0.06), S(-0.085 - pad * 0.7));
    s.lineTo(S(-0.26 - pad * 0.35), S(-0.10 - pad));
    s.lineTo(S(-0.41 - pad), S(-0.03 - pad * 0.5));
    s.closePath();
    return s;
  };

  const trimMesh = new THREE.Mesh(
    projectOntoCrown(new THREE.ExtrudeGeometry(makeMaskShape(0.036), { depth: 0.018, bevelEnabled: false, curveSegments: 10 }), thetaC, vC, 0.002, tilt),
    new THREE.MeshStandardMaterial({ color: "#f6f7fa", roughness: 0.46, metalness: 0.02 }),
  );
  trimMesh.castShadow = true;
  g.add(trimMesh);

  const makeLeftEyePoly = (pad = 0) => {
    const p = new THREE.Shape();
    p.moveTo(S(-0.35 - pad), S(0.008 - pad * 0.25));
    p.lineTo(S(-0.18), S(0.062 + pad));
    p.lineTo(S(-0.07 + pad), S(-0.012 - pad * 0.35));
    p.lineTo(S(-0.32 - pad), S(-0.016 - pad * 0.4));
    p.closePath();
    return p;
  };
  const makeRightEyePoly = (pad = 0) => {
    const p = new THREE.Shape();
    p.moveTo(S(0.09 - pad), S(-0.040 - pad * 0.4));
    p.lineTo(S(0.22), S(0.092 + pad));
    p.lineTo(S(0.38 + pad), S(0.046 + pad * 0.5));
    p.lineTo(S(0.31 + pad * 0.5), S(-0.048 - pad * 0.4));
    p.closePath();
    return p;
  };
  // Smooth cool grey backing matching ref_mask_front.png (unshadowed with subtle emissive fill so eyes read clearly grey!)
  const eyeBackMat = new THREE.MeshStandardMaterial({
    color: "#8c94a3",
    emissive: "#5c6372",
    emissiveIntensity: 0.36,
    roughness: 0.60,
    metalness: 0.08,
    side: THREE.DoubleSide,
  });
  for (const poly of [makeLeftEyePoly(0.018), makeRightEyePoly(0.018)]) {
    const eyeMesh = new THREE.Mesh(projectOntoCrown(new THREE.ShapeGeometry(poly, 4), thetaC, vC, 0.028, tilt), eyeBackMat);
    eyeMesh.receiveShadow = false;
    g.add(eyeMesh);
  }

  // Smooth vertex normals on outward-facing mask triangles using the crown tangent frame (eliminates flat-shaded facets).
  const smoothMaskFrontNormals = (geo: THREE.BufferGeometry) => {
    const pos = geo.getAttribute("position");
    const norm = geo.getAttribute("normal");
    const refCenter = evalCrown(thetaC, vC, BAND_OFFSET);
    const dTh = evalCrown(thetaC - 0.02, vC, BAND_OFFSET).sub(evalCrown(thetaC + 0.02, vC, BAND_OFFSET)).normalize();
    const dV = evalCrown(thetaC, vC + 0.02, BAND_OFFSET).sub(evalCrown(thetaC, vC - 0.02, BAND_OFFSET)).normalize();
    const crownN = new THREE.Vector3().crossVectors(dTh, dV).normalize();
    const p = new THREE.Vector3();
    const n = new THREE.Vector3();
    const out = new THREE.Vector3();
    for (let i = 0; i < pos.count; i++) {
      n.fromBufferAttribute(norm, i);
      if (n.dot(crownN) > 0.55) {
        p.fromBufferAttribute(pos, i).sub(refCenter);
        // Gentle radial curvature matching the curved crown front without hard triangle seams
        out.copy(crownN).addScaledVector(dTh, p.dot(dTh) * 0.42).addScaledVector(dV, p.dot(dV) * 0.25).normalize();
        norm.setXYZ(i, out.x, out.y, out.z);
      }
    }
    norm.needsUpdate = true;
    return geo;
  };

  const maskShape = makeMaskShape(0);
  maskShape.holes.push(new THREE.Path(makeLeftEyePoly(0).getPoints()), new THREE.Path(makeRightEyePoly(0).getPoints()));
  const bodyMesh = new THREE.Mesh(
    smoothMaskFrontNormals(projectOntoCrown(
      new THREE.ExtrudeGeometry(maskShape, { depth: 0.022, bevelEnabled: true, bevelSize: 0.002, bevelThickness: 0.002, bevelSegments: 1, curveSegments: 10 }),
      thetaC, vC, 0.018, tilt,
    )),
    new THREE.MeshStandardMaterial({ color: "#4e0b16", roughness: 0.36, metalness: 0.10 }),
  );
  bodyMesh.castShadow = true;
  g.add(bodyMesh);

  const pearlMat = new THREE.MeshStandardMaterial({ color: "#f9f8fa", roughness: 0.18, metalness: 0.14 });
  const pearlBaseGeo = new THREE.SphereGeometry(S(0.022), 10, 8);
  const pearlGeos: THREE.BufferGeometry[] = [];
  const dots: [number, number][] = [
    [-0.31, 0.072], [-0.25, 0.100], [-0.19, 0.114], [-0.125, 0.114],
    [0.12, 0.105], [0.19, 0.130], [0.27, 0.145], [0.35, 0.145],
  ];
  const cosT = Math.cos(tilt);
  const sinT = Math.sin(tilt);
  for (const [x0, y0] of dots) {
    const sx0 = S(x0);
    const sy0 = S(y0);
    const rx = sx0 * cosT - sy0 * sinT;
    const ry = sx0 * sinT + sy0 * cosT;
    const th = thetaC - rx / 0.80;
    const v = Math.min(0.90, Math.max(0.03, vC + ry / 0.68));
    const pg = pearlBaseGeo.clone();
    const p = evalCrown(th, v, BAND_OFFSET + 0.043);
    pg.translate(p.x, p.y, p.z);
    pearlGeos.push(pg);
  }
  pearlBaseGeo.dispose();
  g.add(new THREE.Mesh(mergeStaticGeos(pearlGeos), pearlMat));
  return g;
}

function makeBroochCapTexture(): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 128;
  c.height = 128;
  const g = c.getContext("2d")!;
  const grad = g.createRadialGradient(54, 48, 8, 64, 64, 64);
  grad.addColorStop(0, "#a83349");
  grad.addColorStop(0.55, "#6b1223");
  grad.addColorStop(1, "#3b0711");
  g.fillStyle = grad;
  g.fillRect(0, 0, 128, 128);
  g.strokeStyle = "rgba(250, 240, 242, 0.85)";
  g.lineWidth = 5;
  g.lineCap = "round";
  g.beginPath();
  g.moveTo(46, 86);
  g.quadraticCurveTo(58, 52, 74, 38);
  g.moveTo(52, 68);
  g.lineTo(80, 68);
  g.stroke();
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/** Approved gathered ruffled bow, ribbon tails, and octagonal brooch attached directly to the new brim. */
function buildBowAndRibbon(): THREE.Group {
  const g = new THREE.Group();
  const tailMat = new THREE.MeshStandardMaterial({ map: heroBowTailTexture(), roughness: 0.46, metalness: 0.06, side: THREE.DoubleSide });
  const solidRedMat = new THREE.MeshStandardMaterial({ color: "#5b0d19", roughness: 0.44, metalness: 0.10, side: THREE.DoubleSide });

  const makeRibbonPatch = (
    theta0: number, theta1: number, s0: number, s1: number,
    mat: THREE.Material, lift = 0.022, ruffleAmp = 0.026, lipCurl = 0, archHeight = 0.04,
  ): THREE.Mesh => {
    const segU = 16;
    const segV = 14;
    const positions: number[] = [];
    const uvs: number[] = [];
    const indices: number[] = [];
    for (let iv = 0; iv <= segV; iv++) {
      const tv = iv / segV;
      const s = s0 + (s1 - s0) * tv;
      const halfSpan = (theta1 - theta0) * 0.5 * (0.56 + 0.62 * tv);
      const thMid = (theta0 + theta1) * 0.5;
      for (let iu = 0; iu <= segU; iu++) {
        const tu = iu / segU;
        const th = thMid + (tu - 0.5) * 2 * halfSpan;
        const arch = Math.sin(tv * Math.PI) * archHeight;
        const pleat = ruffleAmp * (0.5 + 0.5 * Math.sin(tu * Math.PI * 5)) * Math.pow(tv, 0.75);
        const drape = tv > 0.85 ? -lipCurl * 0.4 * Math.pow((tv - 0.85) / 0.15, 1.5) : 0;
        const p = evalBrimTop(th, s, lift + arch + 0.018 * Math.sin(tu * Math.PI) * (1 - tv * 0.35) + pleat + drape);
        positions.push(p.x, p.y, p.z);
        uvs.push(tu, 1 - tv);
      }
    }
    const stride = segU + 1;
    for (let iv = 0; iv < segV; iv++) {
      for (let iu = 0; iu < segU; iu++) {
        const a = iv * stride + iu;
        const b = a + 1;
        const c = a + stride;
        const d = c + 1;
        indices.push(a, b, c, b, d, c);
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, mat);
    m.castShadow = true;
    m.receiveShadow = true;
    return m;
  };

  const makeGatheredLoop = (thStart: number, thEnd: number, sPeak: number, archH: number, widthS: number, mat: THREE.Material) => {
    const p0 = evalBrimTop(thStart, 0.04, 0.032);
    const p1 = evalBrimTop(thStart * 0.7 + thEnd * 0.3, sPeak, archH);
    const p2 = evalBrimTop(thStart * 0.3 + thEnd * 0.7, sPeak + widthS * 0.55, archH * 0.88);
    const p3 = evalBrimTop(thEnd, 0.05, 0.028);
    const curve = new THREE.CatmullRomCurve3([p0, p1, p2, p3]);
    const m = new THREE.Mesh(new THREE.TubeGeometry(curve, 18, 0.052, 8, false), mat);
    m.castShadow = true;
    m.receiveShadow = true;
    return m;
  };

  g.add(makeRibbonPatch(1.14, 1.72, 0.0, 0.42, solidRedMat, 0.022, 0.018, 0, 0.056));
  g.add(makeRibbonPatch(0.74, 1.24, 0.0, 0.98, tailMat, 0.026, 0.040, 0.018, 0.078));
  g.add(makeRibbonPatch(0.18, 0.78, 0.0, 0.96, tailMat, 0.024, 0.036, 0.014, 0.064));
  g.add(makeGatheredLoop(1.06, 1.44, 0.20, 0.10, 0.10, solidRedMat));
  g.add(makeGatheredLoop(0.90, 0.50, 0.22, 0.11, 0.10, solidRedMat));

  const knot = new THREE.Mesh(
    projectOntoCrown(new THREE.BoxGeometry(0.42, 0.11, 0.026, 8, 3, 1), 1.00, 0.10, 0.016, 0.0),
    solidRedMat,
  );
  knot.castShadow = true;
  g.add(knot);

  const broochAnchor = evalBrimTop(0.98, 0.18, 0.140);
  const broochUp = new THREE.Vector3(0.06, 0.88, 0.46).normalize();
  const brooch = new THREE.Group();
  const bezel = new THREE.Mesh(
    new THREE.CylinderGeometry(0.172, 0.186, 0.054, 8),
    new THREE.MeshStandardMaterial({ color: "#b6aeb2", roughness: 0.28, metalness: 0.58 }),
  );
  bezel.scale.set(1.24, 1.0, 0.86);
  brooch.add(bezel);
  const gem = new THREE.Mesh(
    new THREE.CylinderGeometry(0.146, 0.154, 0.062, 8),
    new THREE.MeshStandardMaterial({ map: makeBroochCapTexture(), roughness: 0.16, metalness: 0.28 }),
  );
  gem.scale.set(1.22, 1.0, 0.84);
  brooch.add(gem);
  brooch.position.copy(broochAnchor);
  brooch.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), broochUp);
  brooch.castShadow = true;
  g.add(brooch);
  return g;
}

/** Approved dotted medallion & buckle clasp re-attached flush onto the new custom crown side. */
function buildMedallion(): THREE.Group {
  const g = new THREE.Group();
  const th = 2.86;
  const v = 0.22;
  const anchor = evalCrown(th, v, BAND_OFFSET + 0.026);
  const normal = evalCrownNormal(th, v);

  const discGroup = new THREE.Group();
  discGroup.add(
    new THREE.Mesh(
      new THREE.TorusGeometry(0.200, 0.026, 12, 24),
      new THREE.MeshStandardMaterial({ color: "#3d0912", roughness: 0.36, metalness: 0.30 }),
    ),
  );
  const disc = new THREE.Mesh(
    new THREE.CylinderGeometry(0.200, 0.200, 0.042, 28),
    new THREE.MeshStandardMaterial({ map: heroMedallionTexture(), roughness: 0.32, metalness: 0.46 }),
  );
  disc.rotation.x = Math.PI / 2;
  disc.castShadow = true;
  discGroup.add(disc);
  discGroup.position.copy(anchor);
  discGroup.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), normal);
  discGroup.scale.set(1.14, 0.90, 1);
  g.add(discGroup);

  const claspShape = new THREE.Shape();
  claspShape.moveTo(-0.10, -0.05);
  claspShape.lineTo(0.11, -0.06);
  claspShape.lineTo(0.08, 0.08);
  claspShape.lineTo(0.12, 0.14);
  claspShape.lineTo(0.03, 0.10);
  claspShape.lineTo(-0.08, 0.06);
  claspShape.closePath();
  const claspHole = new THREE.Path();
  claspHole.moveTo(-0.065, -0.02);
  claspHole.lineTo(0.065, -0.025);
  claspHole.lineTo(0.05, 0.045);
  claspHole.lineTo(-0.05, 0.035);
  claspHole.closePath();
  claspShape.holes.push(claspHole);
  const clasp = new THREE.Mesh(
    projectOntoCrown(new THREE.ExtrudeGeometry(claspShape, { depth: 0.020, bevelEnabled: false }), th - 0.18, 0.44, 0.004, -0.14),
    new THREE.MeshStandardMaterial({ color: "#3b0710", roughness: 0.40, metalness: 0.22 }),
  );
  clasp.castShadow = true;
  g.add(clasp);
  return g;
}

/** Approved faceted burgundy bead chains + open 3-hole heart charm attached to the new wavy brim (beads & cords merged into 1 mesh). */
function buildBeadChains(): THREE.Group {
  const g = new THREE.Group();
  const beadMat = new THREE.MeshStandardMaterial({ color: "#33060f", roughness: 0.28, metalness: 0.30 });
  const beadGeo = new THREE.OctahedronGeometry(0.044, 0);
  const beadGeos: THREE.BufferGeometry[] = [];
  const mat4 = new THREE.Matrix4();
  const quat = new THREE.Quaternion();
  const euler = new THREE.Euler();
  const one = new THREE.Vector3(1, 1, 1);

  const addChain = (samples: [number, number, number][], count: number) => {
    const curve = new THREE.CatmullRomCurve3(samples.map(([th, s, lift]) => evalBrimTop(th, s, lift)));
    beadGeos.push(new THREE.TubeGeometry(curve, 24, 0.008, 6, false));
    for (let i = 0; i <= count; i++) {
      const t = i / count;
      const bg = beadGeo.clone();
      euler.set(t * 2.1, t * 1.4, 0.35);
      quat.setFromEuler(euler);
      mat4.compose(curve.getPoint(t), quat, one);
      bg.applyMatrix4(mat4);
      beadGeos.push(bg);
    }
  };

  addChain([[2.98, 0.08, 0.034], [2.68, 0.24, 0.034], [2.32, 0.35, 0.034], [1.92, 0.26, 0.034], [1.62, 0.12, 0.034]], 17);
  addChain([[2.90, 0.12, 0.034], [2.62, 0.48, 0.034], [2.32, 0.78, 0.034], [1.98, 0.90, 0.034], [1.64, 0.72, 0.034], [1.36, 0.36, 0.034]], 25);
  addChain([[2.02, 0.14, 0.036], [2.06, 0.46, 0.036], [2.09, 0.78, 0.036], [2.11, 0.97, 0.034]], 11);
  beadGeo.dispose();

  const mergedBeads = new THREE.Mesh(mergeStaticGeos(beadGeos), beadMat);
  mergedBeads.castShadow = true;
  g.add(mergedBeads);

  const heart = new THREE.Shape();
  heart.moveTo(0, -0.20);
  heart.bezierCurveTo(-0.11, -0.09, -0.18, 0.03, -0.14, 0.12);
  heart.bezierCurveTo(-0.09, 0.20, -0.03, 0.17, 0, 0.10);
  heart.bezierCurveTo(0.03, 0.17, 0.09, 0.20, 0.14, 0.12);
  heart.bezierCurveTo(0.18, 0.03, 0.11, -0.09, 0, -0.20);
  const holeL = new THREE.Path(); holeL.absarc(-0.050, 0.050, 0.028, 0, Math.PI * 2, true);
  const holeR = new THREE.Path(); holeR.absarc(0.050, 0.050, 0.028, 0, Math.PI * 2, true);
  const holeB = new THREE.Path();
  holeB.moveTo(0, -0.02); holeB.lineTo(0.030, -0.065); holeB.lineTo(0, -0.115); holeB.lineTo(-0.030, -0.065); holeB.closePath();
  heart.holes.push(holeL, holeR, holeB);

  const lip = evalBrimSample(2.11, 1.0).pos;
  const charm = new THREE.Mesh(
    new THREE.ExtrudeGeometry(heart, { depth: 0.028, bevelEnabled: true, bevelSize: 0.005, bevelThickness: 0.005, bevelSegments: 2 }),
    new THREE.MeshStandardMaterial({ color: "#3e0711", roughness: 0.34, metalness: 0.24 }),
  );
  charm.position.set(lip.x, lip.y - 0.08, lip.z + 0.03);
  charm.rotation.set(0.32, -0.48, -0.18);
  charm.scale.setScalar(0.84);
  charm.castShadow = true;
  g.add(charm);
  return g;
}

/** Approved compact diagonal fan of 3 broad dark-red leaf sprigs (stems merged into 1 mesh, leaves merged into 1 mesh). */
function buildFeathers(): THREE.Group {
  const g = new THREE.Group();
  const stemMat = new THREE.MeshStandardMaterial({ color: "#3b060e", roughness: 0.58 });
  const leafMat = new THREE.MeshStandardMaterial({ color: "#520d1a", roughness: 0.48, metalness: 0.06, side: THREE.FrontSide });

  const leafShapeR = new THREE.Shape();
  leafShapeR.moveTo(0, 0); leafShapeR.lineTo(0.118, 0.068); leafShapeR.lineTo(0.038, 0.215); leafShapeR.lineTo(-0.072, 0.120); leafShapeR.closePath();
  const leafGeoR = new THREE.ShapeGeometry(leafShapeR, 1);
  const leafShapeL = new THREE.Shape();
  leafShapeL.moveTo(0, 0); leafShapeL.lineTo(0.072, 0.120); leafShapeL.lineTo(-0.038, 0.215); leafShapeL.lineTo(-0.118, 0.068); leafShapeL.closePath();
  const leafGeoL = new THREE.ShapeGeometry(leafShapeL, 1);

  const stemGeos: THREE.BufferGeometry[] = [];
  const leafGeos: THREE.BufferGeometry[] = [];
  const up = new THREE.Vector3(0, 1, 0);
  const qBase = new THREE.Quaternion();
  const qRotZ = new THREE.Quaternion();
  const zAxis = new THREE.Vector3(0, 0, 1);
  const mat4 = new THREE.Matrix4();
  const scl = new THREE.Vector3();

  const addSprig = (rootTheta: number, rootV: number, deltas: [number, number, number][], leafPairs: number, scale = 1) => {
    const root = evalCrown(rootTheta, rootV, -0.012);
    const curve = new THREE.CatmullRomCurve3(deltas.map(([dx, dy, dz]) => new THREE.Vector3(root.x + dx, root.y + dy, root.z + dz)));
    stemGeos.push(new THREE.TubeGeometry(curve, 12, 0.011 * scale, 6, false));
    for (let i = 0; i < leafPairs; i++) {
      const t = 0.26 + (i / Math.max(1, leafPairs - 1)) * 0.62;
      const p = curve.getPoint(t);
      const tang = curve.getTangent(t).normalize();
      const s = scale * (0.80 + 0.30 * Math.sin(((i + 0.5) / leafPairs) * Math.PI));
      for (const side of [-1, 1]) {
        const lg = (side === 1 ? leafGeoR : leafGeoL).clone();
        qBase.setFromUnitVectors(up, tang);
        qRotZ.setFromAxisAngle(zAxis, side * 0.34);
        qBase.multiply(qRotZ);
        scl.set(s, s, s);
        mat4.compose(p, qBase, scl);
        lg.applyMatrix4(mat4);
        leafGeos.push(lg);
      }
    }
  };

  // Traced from front_grid.png (upper-left crown edge fanning up-left!)
  addSprig(2.68, 0.48, [[0, 0, 0], [-0.04, 0.26, -0.03], [-0.08, 0.52, -0.05], [-0.12, 0.74, -0.07]], 4, 0.96);
  addSprig(2.80, 0.44, [[0, 0, 0], [-0.14, 0.20, -0.02], [-0.29, 0.39, -0.04], [-0.43, 0.54, -0.06]], 4, 0.90);
  addSprig(2.90, 0.42, [[0, -0.02, 0], [-0.14, 0.08, -0.02], [-0.28, 0.17, -0.03], [-0.38, 0.24, -0.04]], 3, 0.72);
  leafGeoR.dispose();
  leafGeoL.dispose();

  g.add(new THREE.Mesh(mergeStaticGeos(stemGeos), stemMat));
  g.add(new THREE.Mesh(mergeStaticGeos(leafGeos), leafMat));
  return g;
}

/** Assemble the rebuilt control-point hero hat (ZERO spheres/discs/cylinders on crown or brim!). */
export function buildHeroHat(): THREE.Group {
  const hat = new THREE.Group();
  hat.name = "heroHat";

  const topHatMat = new THREE.MeshStandardMaterial({ map: heroHatTexture(), color: "#f6f7fa", roughness: 0.74, metalness: 0.02 });
  const crownMat = new THREE.MeshStandardMaterial({ map: heroCrownTexture(), color: "#f6f7fa", roughness: 0.78, metalness: 0.02 });
  const underHatMat = new THREE.MeshStandardMaterial({ color: "#f3f1ec", emissive: "#eae6de", emissiveIntensity: 0.30, roughness: 0.88, metalness: 0 });

  const brimTop = new THREE.Mesh(makeCustomBrimSurface(1), topHatMat);
  brimTop.castShadow = true;
  brimTop.receiveShadow = true;
  hat.add(brimTop);

  const brimBot = new THREE.Mesh(makeCustomBrimSurface(-1), underHatMat);
  hat.add(brimBot);

  const brimLip = new THREE.Mesh(makeCustomBrimLip(), topHatMat);
  brimLip.castShadow = true;
  brimLip.receiveShadow = true;
  hat.add(brimLip);

  const crown = new THREE.Mesh(makeCustomCrownMesh(), crownMat);
  crown.castShadow = true;
  crown.receiveShadow = true;
  hat.add(crown);

  const band = new THREE.Mesh(
    makeCustomBandMesh(),
    new THREE.MeshStandardMaterial({ color: HERO_COLORS.bandRed, roughness: 0.64, metalness: 0.05 }),
  );
  band.castShadow = true;
  band.receiveShadow = true;
  hat.add(band);

  // Approved accessories re-attached directly onto the new custom lofted surfaces
  hat.add(buildMask());
  hat.add(buildBowAndRibbon());
  hat.add(buildMedallion());
  hat.add(buildBeadChains());
  hat.add(buildFeathers());

  // Slant is baked directly into the traced control points! Zero global rotation hack.
  return hat;
}
