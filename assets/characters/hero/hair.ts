// Hero's full, messy white hair with thin dark-wine-red streaks built from 44 wide, chunky,
// layered, flipped, curved alphaTest hair cards over a solid white base cap (5 fast meshes total).
// - Reuses the approved test-clump Canvas2D lock style (4-5 plump sweeping S/J-curved ribbons per
//   card so locks read clearly at closeup distance — never shreddy thin grass!).
// - Every card vertex is clamped OUTSIDE the head/face ellipsoid and BELOW the custom hat brim
//   underside spline so hair never pokes through the hat or clips into the face.
import * as THREE from "three";

// ============================================================================================
// 1. HAT BRIM UNDERSIDE & HEAD BOUNDS (mirrors hat.ts so cards stay cleanly underneath brim!)
// ============================================================================================

type Ctrl4 = [number, number, number, number]; // [x, y, z, halfThick]

const BRIM_INNER_RING: Ctrl4[] = [
  [0.79, 1.32, 0.00, 0.072],
  [0.58, 1.24, 0.58, 0.072],
  [0.00, 1.15, 0.78, 0.070],
  [-0.60, 1.06, 0.58, 0.070],
  [-0.80, 1.04, 0.00, 0.072],
  [-0.60, 1.12, -0.58, 0.076],
  [0.00, 1.20, -0.79, 0.078],
  [0.58, 1.28, -0.58, 0.074],
];

const BRIM_MID_RING: Ctrl4[] = [
  [1.15, 1.28, 0.02, 0.062],
  [0.92, 1.18, 0.84, 0.060],
  [0.02, 1.05, 1.16, 0.062],
  [-0.90, 0.86, 0.90, 0.064],
  [-1.18, 0.92, 0.04, 0.066],
  [-0.96, 1.18, -0.88, 0.070],
  [-0.02, 1.28, -1.18, 0.072],
  [0.90, 1.24, -0.84, 0.066],
];

const BRIM_OUTER_RING: Ctrl4[] = [
  [1.46, 1.40, 0.04, 0.046],
  [1.22, 1.22, 1.02, 0.046],
  [0.04, 1.00, 1.44, 0.050],
  [-1.14, 0.72, 1.16, 0.052],
  [-1.50, 0.84, 0.06, 0.054],
  [-1.28, 1.20, -1.14, 0.062],
  [-0.04, 1.32, -1.48, 0.064],
  [1.20, 1.18, -1.06, 0.054],
];

function samplePeriodicRing(ring: Ctrl4[], theta: number): Ctrl4 {
  const n = ring.length;
  const norm = (((theta / (Math.PI * 2)) % 1) + 1) % 1;
  const f = norm * n;
  const i1 = Math.floor(f) % n;
  const t = f - Math.floor(f);
  const i0 = (i1 - 1 + n) % n;
  const i2 = (i1 + 1) % n;
  const i3 = (i1 + 2) % n;
  const p0 = ring[i0], p1 = ring[i1], p2 = ring[i2], p3 = ring[i3];
  const t2 = t * t, t3 = t2 * t;
  const out: Ctrl4 = [0, 0, 0, 0];
  for (let k = 0; k < 4; k++) {
    out[k] = 0.5 * (
      2 * p1[k] +
      (-p0[k] + p2[k]) * t +
      (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
      (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3
    );
  }
  return out;
}

function brimUndersideY(x: number, z: number): number {
  const theta = Math.atan2(z, x);
  const p0 = samplePeriodicRing(BRIM_INNER_RING, theta);
  const p1 = samplePeriodicRing(BRIM_MID_RING, theta);
  const p2 = samplePeriodicRing(BRIM_OUTER_RING, theta);
  const r = Math.hypot(x, z);
  const r0 = Math.hypot(p0[0], p0[2]);
  const r1 = Math.hypot(p1[0], p1[2]);
  const r2 = Math.hypot(p2[0], p2[2]);
  const y0 = p0[1] - p0[3];
  const y1 = p1[1] - p1[3];
  const y2 = p2[1] - p2[3];
  if (r <= r0) return y0 + 0.08;
  if (r <= r1) {
    const t = (r - r0) / Math.max(0.01, r1 - r0);
    return y0 + (y1 - y0) * t;
  }
  const t = Math.min(1, (r - r1) / Math.max(0.01, r2 - r1));
  return y1 + (y2 - y1) * t;
}

function headRadiusAtY(y: number): number {
  const hy = Math.max(0, Math.min(1.2, y / 0.96));
  const prof: [number, number][] = [
    [0.0, 0.36], [0.06, 0.52], [0.18, 0.59], [0.30, 0.60],
    [0.92, 0.60], [1.06, 0.57], [1.16, 0.48], [1.20, 0.32],
  ];
  for (let i = 0; i < prof.length - 1; i++) {
    const [y0, r0] = prof[i];
    const [y1, r1] = prof[i + 1];
    if (hy <= y1) {
      const t = (hy - y0) / Math.max(0.001, y1 - y0);
      return r0 + (r1 - r0) * t;
    }
  }
  return 0.60;
}

// ============================================================================================
// 2. CANVAS2D HAIR-CARD TEXTURES (4 bespoke sheets, plump chunky curved anime locks!)
// ============================================================================================

type LockSpec = {
  x0: number; y0: number;
  cx1: number; cy1: number;
  cx2: number; cy2: number;
  x1: number; y1: number;
  wMax: number;
  bellyAt: number;
  taperPow: number;
  redSide: -1 | 0 | 1;
  redWidth: number;
  redStart: number;
  redStrength: number;
  shadeTop: string;
  shadeMid: string;
  shadeTip: string;
  edgeDark?: string;
};

function bezPt(p0: number, p1: number, p2: number, p3: number, t: number): number {
  const u = 1 - t;
  return u * u * u * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t * t * t * p3;
}
function bezTan(p0: number, p1: number, p2: number, p3: number, t: number): number {
  const u = 1 - t;
  return 3 * u * u * (p1 - p0) + 6 * u * t * (p2 - p1) + 3 * t * t * (p3 - p2);
}

function lockHalfWidth(t: number, wMax: number, bellyAt: number, taperPow: number): number {
  if (t <= bellyAt) {
    const s = Math.max(0, t / Math.max(0.05, bellyAt));
    return wMax * 0.5 * (0.72 + 0.28 * Math.sin(s * Math.PI * 0.5));
  }
  const rem = Math.max(0, 1 - (t - bellyAt) / Math.max(0.05, 1 - bellyAt));
  return wMax * 0.5 * Math.pow(rem, taperPow);
}

function paintCardCanvas(locks: LockSpec[], rootPoly?: [number, number][]): HTMLCanvasElement {
  const W = 512;
  const H = 512;
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  const g = c.getContext("2d")!;
  g.clearRect(0, 0, W, H);

  if (rootPoly && rootPoly.length >= 3) {
    const rg = g.createLinearGradient(0, 0, 0, H * 0.30);
    rg.addColorStop(0.0, "#e6e7ef");
    rg.addColorStop(0.65, "#eeeff6");
    rg.addColorStop(1.0, "rgba(235, 236, 244, 0.0)");
    g.fillStyle = rg;
    g.beginPath();
    g.moveTo(rootPoly[0][0] * W, rootPoly[0][1] * H);
    for (let i = 1; i < rootPoly.length; i++) g.lineTo(rootPoly[i][0] * W, rootPoly[i][1] * H);
    g.closePath();
    g.fill();
  }

  for (const lk of locks) {
    const steps = 44;
    const leftPts: [number, number][] = [];
    const rightPts: [number, number][] = [];
    const midPts: [number, number][] = [];
    const norms: [number, number][] = [];

    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      const x = bezPt(lk.x0, lk.cx1, lk.cx2, lk.x1, t) * W;
      const y = bezPt(lk.y0, lk.cy1, lk.cy2, lk.y1, t) * H;
      const tx = bezTan(lk.x0, lk.cx1, lk.cx2, lk.x1, t) * W;
      const ty = bezTan(lk.y0, lk.cy1, lk.cy2, lk.y1, t) * H;
      const len = Math.hypot(tx, ty) || 1;
      const nx = -ty / len;
      const ny = tx / len;
      const hw = lockHalfWidth(t, lk.wMax, lk.bellyAt, lk.taperPow) * W;
      midPts.push([x, y]);
      norms.push([nx, ny]);
      leftPts.push([x - nx * hw, y - ny * hw]);
      rightPts.push([x + nx * hw, y + ny * hw]);
    }

    const traceSilhouette = () => {
      g.beginPath();
      g.moveTo(leftPts[0][0], leftPts[0][1]);
      for (let i = 1; i <= steps; i++) g.lineTo(leftPts[i][0], leftPts[i][1]);
      for (let i = steps; i >= 0; i--) g.lineTo(rightPts[i][0], rightPts[i][1]);
      g.closePath();
    };

    g.save();
    traceSilhouette();
    g.clip();

    // Silky cool-white -> soft lavender-grey body
    const bGrad = g.createLinearGradient(lk.x0 * W, lk.y0 * H, lk.x1 * W, lk.y1 * H);
    bGrad.addColorStop(0.0, lk.shadeTop);
    bGrad.addColorStop(0.45, lk.shadeMid);
    bGrad.addColorStop(1.0, lk.shadeTip);
    g.fillStyle = bGrad;
    g.fillRect(0, 0, W, H);

    // Subtle silky fiber lines (very gentle so locks read smooth and plump, not noisy!)
    for (const [frac, alpha, width] of [
      [-0.28, 0.16, 2.2],
      [0.08, 0.12, 1.8],
      [0.32, 0.14, 2.0],
    ] as const) {
      g.strokeStyle = `rgba(156, 154, 176, ${alpha})`;
      g.lineWidth = width;
      g.beginPath();
      for (let i = 0; i <= steps; i++) {
        const hw = lockHalfWidth(i / steps, lk.wMax, lk.bellyAt, lk.taperPow) * W;
        const px = midPts[i][0] + norms[i][0] * hw * frac;
        const py = midPts[i][1] + norms[i][1] * hw * frac;
        if (i === 0) g.moveTo(px, py);
        else g.lineTo(px, py);
      }
      g.stroke();
    }

    // Signature thin dusty dark-wine-red concave crescent tapering into the razor tip!
    if (lk.redSide !== 0 && lk.redStrength > 0) {
      const outer = lk.redSide === 1 ? rightPts : leftPts;
      const innerPts: [number, number][] = [];
      const softPts: [number, number][] = [];
      for (let i = 0; i <= steps; i++) {
        const t = i / steps;
        const hw = lockHalfWidth(t, lk.wMax, lk.bellyAt, lk.taperPow) * W;
        const grow = Math.min(1, Math.max(0, (t - lk.redStart) / Math.max(0.15, 0.86 - lk.redStart)));
        const cover = lk.redWidth * (0.20 + 0.80 * Math.pow(grow, 0.86)) + 0.36 * Math.pow(t, 3.0);
        const clamped = Math.min(1.55, cover);
        const shift = lk.redSide * (1 - clamped) * hw;
        innerPts.push([midPts[i][0] + norms[i][0] * shift, midPts[i][1] + norms[i][1] * shift]);

        const softShift = lk.redSide * (1 - Math.min(1.85, clamped + 0.24)) * hw;
        softPts.push([midPts[i][0] + norms[i][0] * softShift, midPts[i][1] + norms[i][1] * softShift]);
      }

      const spx = bezPt(lk.x0, lk.cx1, lk.cx2, lk.x1, Math.max(0, lk.redStart - 0.05));
      const spy = bezPt(lk.y0, lk.cy1, lk.cy2, lk.y1, Math.max(0, lk.redStart - 0.05));
      const mGrad = g.createLinearGradient(spx * W, spy * H, lk.x1 * W, lk.y1 * H);
      mGrad.addColorStop(0.0, "rgba(182, 134, 146, 0.0)");
      mGrad.addColorStop(0.32, `rgba(156, 86, 102, ${(0.50 * lk.redStrength).toFixed(2)})`);
      mGrad.addColorStop(0.72, `rgba(108, 34, 50, ${(0.80 * lk.redStrength).toFixed(2)})`);
      mGrad.addColorStop(1.0, `rgba(68, 14, 26, ${(0.92 * lk.redStrength).toFixed(2)})`);
      g.beginPath();
      g.moveTo(outer[0][0], outer[0][1]);
      for (let i = 1; i <= steps; i++) g.lineTo(outer[i][0], outer[i][1]);
      for (let i = steps; i >= 0; i--) g.lineTo(softPts[i][0], softPts[i][1]);
      g.closePath();
      g.fillStyle = mGrad;
      g.fill();

      const rGrad = g.createLinearGradient(spx * W, spy * H, lk.x1 * W, lk.y1 * H);
      rGrad.addColorStop(0.0, "rgba(136, 48, 66, 0.0)");
      rGrad.addColorStop(0.30, `rgba(120, 32, 50, ${(0.68 * lk.redStrength).toFixed(2)})`);
      rGrad.addColorStop(0.66, `rgba(88, 18, 32, ${(0.90 * lk.redStrength).toFixed(2)})`);
      rGrad.addColorStop(0.92, "#520f1c");
      rGrad.addColorStop(1.0, "#380710");
      g.beginPath();
      g.moveTo(outer[0][0], outer[0][1]);
      for (let i = 1; i <= steps; i++) g.lineTo(outer[i][0], outer[i][1]);
      for (let i = steps; i >= 0; i--) g.lineTo(innerPts[i][0], innerPts[i][1]);
      g.closePath();
      g.fillStyle = rGrad;
      g.fill();
    }

    // Soft bright white highlight along opposite convex flank
    const bright = lk.redSide === 1 ? leftPts : rightPts;
    g.strokeStyle = "rgba(255, 255, 255, 0.78)";
    g.lineWidth = Math.max(4, lk.wMax * W * 0.14);
    g.lineCap = "round";
    g.beginPath();
    for (let i = 3; i <= Math.floor(steps * 0.78); i++) {
      const px = bright[i][0] * 0.68 + midPts[i][0] * 0.32;
      const py = bright[i][1] * 0.68 + midPts[i][1] * 0.32;
      if (i === 3) g.moveTo(px, py);
      else g.lineTo(px, py);
    }
    g.stroke();

    if (lk.edgeDark) {
      g.strokeStyle = lk.edgeDark;
      g.lineWidth = 2.6;
      traceSilhouette();
      g.stroke();
    }
    g.restore();
  }
  return c;
}

// --- Card 0: Broad cool-white fluffy inner volume (3-4 plump locks, mostly crisp white!) ---
const CARD_BACK_VOLUME: LockSpec[] = [
  { x0: 0.24, y0: 0.00, cx1: 0.12, cy1: 0.28, cx2: 0.08, cy2: 0.56, x1: 0.02, y1: 0.74, wMax: 0.30, bellyAt: 0.36, taperPow: 1.24, redSide: -1, redWidth: 0.24, redStart: 0.30, redStrength: 0.55, shadeTop: "#e6e7f0", shadeMid: "#dadcE6", shadeTip: "#ccccda" },
  { x0: 0.44, y0: 0.00, cx1: 0.36, cy1: 0.34, cx2: 0.34, cy2: 0.68, x1: 0.48, y1: 0.94, wMax: 0.38, bellyAt: 0.40, taperPow: 1.20, redSide: 0,  redWidth: 0.0,  redStart: 0.5,  redStrength: 0.0,  shadeTop: "#ecedf5", shadeMid: "#e1e2ec", shadeTip: "#d3d4df", edgeDark: "rgba(156,154,172,0.22)" },
  { x0: 0.62, y0: 0.00, cx1: 0.60, cy1: 0.34, cx2: 0.68, cy2: 0.64, x1: 0.92, y1: 0.72, wMax: 0.34, bellyAt: 0.38, taperPow: 1.22, redSide: 1,  redWidth: 0.28, redStart: 0.26, redStrength: 0.68, shadeTop: "#e8e9f2", shadeMid: "#dcdde7", shadeTip: "#cfceda" },
  { x0: 0.70, y0: 0.00, cx1: 0.78, cy1: 0.22, cx2: 0.86, cy2: 0.40, x1: 0.98, y1: 0.34, wMax: 0.24, bellyAt: 0.30, taperPow: 1.25, redSide: 0,  redWidth: 0.0,  redStart: 0.5,  redStrength: 0.0,  shadeTop: "#ececf4", shadeMid: "#e1e2ec", shadeTip: "#d4d4df", edgeDark: "rgba(156,154,172,0.20)" },
];

// --- Card 1: Chunky Hero S/J-curved bangs & side locks (matching approved test-clump silhouette!) ---
const CARD_HERO_SWOOPS: LockSpec[] = [
  // Left scooping lock curving softly left & up
  { x0: 0.26, y0: 0.00, cx1: 0.14, cy1: 0.24, cx2: 0.06, cy2: 0.48, x1: 0.03, y1: 0.58, wMax: 0.26, bellyAt: 0.32, taperPow: 1.26, redSide: 1,  redWidth: 0.30, redStart: 0.24, redStrength: 0.86, shadeTop: "#f5f6fb", shadeMid: "#ededf5", shadeTip: "#dedce6" },
  // Broad center-left pure white lock curling gently inward-right
  { x0: 0.40, y0: 0.00, cx1: 0.30, cy1: 0.32, cx2: 0.28, cy2: 0.64, x1: 0.46, y1: 0.88, wMax: 0.28, bellyAt: 0.34, taperPow: 1.24, redSide: -1, redWidth: 0.34, redStart: 0.24, redStrength: 0.92, shadeTop: "#f8f8fc", shadeMid: "#f0f0f7", shadeTip: "#e1e0ea" },
  // Big iconic center S-swoop hooking boldly right-and-up!
  { x0: 0.54, y0: 0.00, cx1: 0.48, cy1: 0.28, cx2: 0.54, cy2: 0.64, x1: 0.86, y1: 0.68, wMax: 0.29, bellyAt: 0.34, taperPow: 1.24, redSide: 1,  redWidth: 0.34, redStart: 0.20, redStrength: 0.95, shadeTop: "#fafafd", shadeMid: "#f2f2f8", shadeTip: "#e3e1eb" },
  // Sweeping upper-right anime flame curl hooking high upward!
  { x0: 0.64, y0: 0.00, cx1: 0.68, cy1: 0.24, cx2: 0.80, cy2: 0.42, x1: 0.97, y1: 0.30, wMax: 0.23, bellyAt: 0.30, taperPow: 1.30, redSide: 1,  redWidth: 0.38, redStart: 0.22, redStrength: 0.92, shadeTop: "#fafafd", shadeMid: "#f3f3f9", shadeTip: "#e2dfe9" },
  // Soft white secondary lower-left curl breaking monotony
  { x0: 0.36, y0: 0.00, cx1: 0.28, cy1: 0.26, cx2: 0.18, cy2: 0.56, x1: 0.16, y1: 0.78, wMax: 0.22, bellyAt: 0.30, taperPow: 1.28, redSide: 0,  redWidth: 0.0,  redStart: 0.5,  redStrength: 0.0,  shadeTop: "#fbfbfd", shadeMid: "#f3f3f9", shadeTip: "#e4e4ee", edgeDark: "rgba(154,152,172,0.28)" },
];

// --- Card 2: Outer airy proud curled wisps (3-4 clean crisp flicks, white + thin wine-red curls!) ---
const CARD_FRONT_WISPS: LockSpec[] = [
  { x0: 0.30, y0: 0.00, cx1: 0.22, cy1: 0.20, cx2: 0.12, cy2: 0.42, x1: 0.04, y1: 0.40, wMax: 0.18, bellyAt: 0.28, taperPow: 1.34, redSide: 1,  redWidth: 0.40, redStart: 0.18, redStrength: 0.94, shadeTop: "#ffffff", shadeMid: "#f5f5fa", shadeTip: "#e6e4ee" },
  { x0: 0.46, y0: 0.00, cx1: 0.42, cy1: 0.28, cx2: 0.46, cy2: 0.56, x1: 0.68, y1: 0.64, wMax: 0.19, bellyAt: 0.30, taperPow: 1.34, redSide: 0,  redWidth: 0.0,  redStart: 0.5,  redStrength: 0.0,  shadeTop: "#ffffff", shadeMid: "#f7f7fb", shadeTip: "#eae9f2", edgeDark: "rgba(156,152,172,0.32)" },
  { x0: 0.60, y0: 0.00, cx1: 0.64, cy1: 0.20, cx2: 0.76, cy2: 0.38, x1: 0.94, y1: 0.26, wMax: 0.17, bellyAt: 0.28, taperPow: 1.36, redSide: 1,  redWidth: 0.44, redStart: 0.16, redStrength: 0.96, shadeTop: "#fdfdfe", shadeMid: "#f3f3f9", shadeTip: "#e4e0ea" },
  { x0: 0.38, y0: 0.00, cx1: 0.34, cy1: 0.30, cx2: 0.28, cy2: 0.62, x1: 0.42, y1: 0.80, wMax: 0.16, bellyAt: 0.30, taperPow: 1.34, redSide: -1, redWidth: 0.40, redStart: 0.22, redStrength: 0.90, shadeTop: "#ffffff", shadeMid: "#f3f3f9", shadeTip: "#e4e1eb" },
];

// --- Card 3: Longer chunky draping back-hair locks descending to neck & splaying cleanly outward! ---
const CARD_BACK_LONG: LockSpec[] = [
  { x0: 0.24, y0: 0.00, cx1: 0.16, cy1: 0.34, cx2: 0.12, cy2: 0.66, x1: 0.03, y1: 0.84, wMax: 0.28, bellyAt: 0.38, taperPow: 1.28, redSide: -1, redWidth: 0.30, redStart: 0.28, redStrength: 0.84, shadeTop: "#eff0f7", shadeMid: "#e4e5ee", shadeTip: "#d6d4e0" },
  { x0: 0.42, y0: 0.00, cx1: 0.38, cy1: 0.38, cx2: 0.36, cy2: 0.72, x1: 0.26, y1: 0.96, wMax: 0.34, bellyAt: 0.44, taperPow: 1.22, redSide: 0,  redWidth: 0.0,  redStart: 0.5,  redStrength: 0.0,  shadeTop: "#f6f7fb", shadeMid: "#ececf4", shadeTip: "#dfdfe9", edgeDark: "rgba(156,154,174,0.24)" },
  { x0: 0.58, y0: 0.00, cx1: 0.58, cy1: 0.38, cx2: 0.60, cy2: 0.74, x1: 0.66, y1: 0.98, wMax: 0.32, bellyAt: 0.42, taperPow: 1.22, redSide: 1,  redWidth: 0.28, redStart: 0.30, redStrength: 0.88, shadeTop: "#f3f4fa", shadeMid: "#e7e8f1", shadeTip: "#d9d8e4" },
  { x0: 0.74, y0: 0.00, cx1: 0.76, cy1: 0.32, cx2: 0.84, cy2: 0.62, x1: 0.97, y1: 0.76, wMax: 0.26, bellyAt: 0.36, taperPow: 1.28, redSide: 1,  redWidth: 0.34, redStart: 0.24, redStrength: 0.92, shadeTop: "#f0f1f8", shadeMid: "#e4e5ee", shadeTip: "#d6d4e0" },
];

type TexId = 0 | 1 | 2 | 3;

const matCache: THREE.MeshStandardMaterial[] = [];
function getCardMaterials(): THREE.MeshStandardMaterial[] {
  if (matCache.length === 4) return matCache;
  const canvases = [
    paintCardCanvas(CARD_BACK_VOLUME, [[0.20, 0], [0.74, 0], [0.70, 0.24], [0.22, 0.24]]),
    paintCardCanvas(CARD_HERO_SWOOPS, [[0.24, 0], [0.68, 0], [0.64, 0.16], [0.26, 0.16]]),
    paintCardCanvas(CARD_FRONT_WISPS),
    paintCardCanvas(CARD_BACK_LONG, [[0.22, 0], [0.78, 0], [0.74, 0.26], [0.24, 0.26]]),
  ];
  for (const c of canvases) {
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    matCache.push(new THREE.MeshStandardMaterial({
      map: t,
      alphaTest: 0.45,
      roughness: 0.62,
      metalness: 0.02,
      side: THREE.DoubleSide,
    }));
  }
  return matCache;
}

// ============================================================================================
// 3. GEOMETRY HELPERS (merge, solid white base cap, wide head/brim-clamped hair cards!)
// ============================================================================================

function mergeGeos(geos: THREE.BufferGeometry[]): THREE.BufferGeometry {
  let totalVerts = 0;
  let totalIdx = 0;
  for (const g of geos) {
    totalVerts += g.getAttribute("position").count;
    totalIdx += g.index ? g.index.count : g.getAttribute("position").count;
  }
  const positions = new Float32Array(totalVerts * 3);
  const normals = new Float32Array(totalVerts * 3);
  const uvs = new Float32Array(totalVerts * 2);
  const indices = new Uint32Array(totalIdx);

  let vOffset = 0;
  let iOffset = 0;
  for (const g of geos) {
    const p = g.getAttribute("position");
    const n = g.getAttribute("normal");
    const u = g.getAttribute("uv");
    positions.set(p.array as Float32Array, vOffset * 3);
    normals.set(n.array as Float32Array, vOffset * 3);
    uvs.set(u.array as Float32Array, vOffset * 2);
    if (g.index) {
      const idx = g.index.array;
      for (let k = 0; k < idx.length; k++) indices[iOffset + k] = idx[k] + vOffset;
      iOffset += idx.length;
    } else {
      for (let k = 0; k < p.count; k++) indices[iOffset + k] = vOffset + k;
      iOffset += p.count;
    }
    vOffset += p.count;
    g.dispose();
  }

  const out = new THREE.BufferGeometry();
  out.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  out.setAttribute("normal", new THREE.BufferAttribute(normals, 3));
  out.setAttribute("uv", new THREE.BufferAttribute(uvs, 2));
  out.setIndex(new THREE.BufferAttribute(indices, 1));
  return out;
}

function makeLoftedShell(
  rows: [number, number, number, number][],
  aStart: number,
  aSpan: number,
  taperEnds: boolean,
): THREE.BufferGeometry {
  const segs = 32;
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  for (let ir = 0; ir < rows.length; ir++) {
    const [y, fz, sx, bz] = rows[ir];
    for (let ia = 0; ia <= segs; ia++) {
      const u = ia / segs;
      const a = aStart + u * aSpan;
      const ca = Math.cos(a), sa = Math.sin(a);
      const zScale = sa >= 0 ? fz : bz;
      const endTaper = taperEnds ? 0.88 + 0.12 * Math.sin(u * Math.PI) : 1;
      positions.push(ca * sx * endTaper, y, sa * zScale);
      uvs.push(u, 1 - ir / (rows.length - 1));
    }
  }
  const stride = segs + 1;
  for (let ir = 0; ir < rows.length - 1; ir++) {
    for (let ia = 0; ia < segs; ia++) {
      const a = ir * stride + ia, b = a + 1, c = a + stride, d = c + 1;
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

/** Solid white base cap sealing crown underside + nape/sides + brow roots (zero scalp or gaps!). */
function buildBaseCapGeo(): THREE.BufferGeometry {
  const upperCap = makeLoftedShell(
    [
      [1.24, 0.56, 0.62, 0.58],
      [1.08, 0.66, 0.72, 0.68],
      [0.86, 0.58, 0.74, 0.74],
    ],
    0,
    Math.PI * 2,
    false,
  );
  const backNape = makeLoftedShell(
    [
      [1.06, 0.50, 0.69, 0.69],
      [0.82, 0.40, 0.73, 0.75],
      [0.52, 0.24, 0.73, 0.79],
      [0.24, 0.14, 0.67, 0.77],
      [0.03, 0.08, 0.60, 0.69],
    ],
    Math.PI * 0.94,
    Math.PI * 1.12,
    true,
  );
  const frontBrowCap = makeLoftedShell(
    [
      [1.10, 0.67, 0.70, 0.66],
      [0.94, 0.67, 0.71, 0.67],
      [0.80, 0.64, 0.70, 0.65],
    ],
    Math.PI * 0.08,
    Math.PI * 0.84,
    true,
  );
  return mergeGeos([upperCap, backNape, frontBrowCap]);
}

interface CardSpec {
  tex: TexId;
  theta: number;    // 90°=FRONT (+Z), 0°=CHAR LEFT (+X), 180°=CHAR RIGHT (-X), 270°=BACK (-Z)
  yTop: number;
  rOut: number;
  w: number;        // WIDE planar/arc span (0.85..1.45) so locks render chunky & silky!
  h: number;
  bend: number;     // outward belly curvature
  flipTip: number;  // bold outward flare/curl at tips!
  swoop: number;    // sideways drift at tips
  cup: number;      // soft horizontal cup
  wrap: number;     // angular wrap factor (higher hugs head, lower flares flat wing!)
  pitch: number;    // outward tilt
  roll: number;     // sideways lean
  flipX?: boolean;
}

function buildHairCardGeo(c: CardSpec): THREE.BufferGeometry {
  const segX = 10;
  const segY = 12;
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];

  const cosA = Math.cos(c.theta);
  const sinA = Math.sin(c.theta);
  const tanX = -sinA;
  const tanZ = cosA;

  const sinP = Math.sin(c.pitch);
  const cosP = Math.cos(c.pitch);
  const sinR = Math.sin(c.roll);
  const cosR = Math.cos(c.roll);

  for (let iy = 0; iy <= segY; iy++) {
    const v = iy / segY;
    const archCurve = c.bend * Math.sin(v * Math.PI * 0.78) + c.flipTip * Math.pow(v, 2.05);
    const tangDrift = c.swoop * Math.pow(v, 1.45);
    const dy = -v * c.h;

    for (let ix = 0; ix <= segX; ix++) {
      const u = ix / segX;
      const nx = (u - 0.5) * 2;
      const lx = nx * c.w * 0.5 + tangDrift;
      const ly = dy;
      const lz = archCurve - c.cup * nx * nx;

      const rx = lx * cosR - ly * sinR;
      const ry0 = lx * sinR + ly * cosR;
      const ry = ry0 * cosP - lz * sinP;
      const rz = ry0 * sinP + lz * cosP;

      const thV = c.theta + rx * c.wrap;
      const baseY = c.yTop + ry;
      const headR = headRadiusAtY(baseY);
      const ex = 1.11 * headR;
      const ez = 1.06 * headR;

      const rBaseX = Math.cos(thV) * ex;
      const rBaseZ = Math.sin(thV) * ez;
      const outLen = Math.hypot(rBaseX, rBaseZ) || 1;
      const outNX = rBaseX / outLen;
      const outNZ = rBaseZ / outLen;

      const rPush = c.rOut + rz;
      let px = rBaseX + outNX * rPush + tanX * rx * (1 - c.wrap * 0.55);
      let pz = rBaseZ + outNZ * rPush + tanZ * rx * (1 - c.wrap * 0.55);
      let py = baseY;

      // Clamp 1: strictly OUTSIDE head/face ellipsoid (zero skin clipping!)
      const ellD = Math.hypot(px / (1.11 * headR + 0.036), pz / (1.06 * headR + 0.036));
      if (ellD < 1.0 && py > -0.04 && py < 1.12) {
        const push = 1.0 / Math.max(0.05, ellD);
        px *= push;
        pz *= push;
      }

      // Clamp 2: strictly BELOW hat brim underside (zero poking through hat!)
      const rHoriz = Math.hypot(px, pz);
      if (rHoriz > 0.63) {
        const maxY = brimUndersideY(px, pz) - 0.024;
        if (py > maxY) py = maxY;
      } else {
        py = Math.min(py, 1.24);
      }

      positions.push(px, py, pz);
      uvs.push(c.flipX ? 1 - u : u, 1 - v);
    }
  }

  const stride = segX + 1;
  for (let iy = 0; iy < segY; iy++) {
    for (let ix = 0; ix < segX; ix++) {
      const a = iy * stride + ix;
      const b = a + 1;
      const d = a + stride;
      const e = d + 1;
      indices.push(a, d, b, b, d, e);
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
// 4. FULL HEAD LAYOUT: 44 WIDE, CHUNKY, FLIPPED, LAYERED CARDS (3 shells around 360°)
//    theta: 90°=FRONT (+Z), 0°=CHAR LEFT (+X / viewer right), 180°=CHAR RIGHT (-X / viewer left), 270°=BACK (-Z)
// ============================================================================================

const d2r = Math.PI / 180;
const C = (
  tex: TexId,
  deg: number,
  yTop: number,
  rOut: number,
  w: number,
  h: number,
  bend: number,
  flipTip: number,
  swoop: number,
  cup: number,
  wrap: number,
  pitch: number,
  roll: number,
  flipX = false,
): CardSpec => ({ tex, theta: deg * d2r, yTop, rOut, w, h, bend, flipTip, swoop, cup, wrap, pitch, roll, flipX });

const HERO_CARDS: CardSpec[] = [
  // ========================================================================
  // LAYER A: INNER FULL VOLUME (14 huge broad white cards sealing 360°!)
  // ========================================================================
  // Front forehead inner fringe (above upper eyelids Y≈0.67!)
  C(0, 122, 1.06, 0.04, 0.96, 0.42, 0.06, 0.10, -0.06, 0.08, 0.85, 0.06,  0.08, false),
  C(0,  90, 1.12, 0.04, 0.96, 0.44, 0.07, 0.10,  0.05, 0.08, 0.85, 0.07, -0.05, true),
  C(0,  58, 1.15, 0.04, 0.98, 0.46, 0.06, 0.12,  0.08, 0.08, 0.85, 0.08, -0.08, false),

  // Char LEFT side (+X) wrapping round behind ear
  C(0,  28, 1.18, 0.05, 1.08, 0.72, 0.09, 0.18, -0.10, 0.09, 0.82, 0.10,  0.06, true),
  C(0,   0, 1.18, 0.05, 1.14, 0.92, 0.10, 0.22, -0.12, 0.10, 0.80, 0.11,  0.04, false),
  C(3, 330, 1.16, 0.05, 1.24, 1.10, 0.10, 0.24, -0.14, 0.10, 0.80, 0.10,  0.06, true),

  // Back inner long volume (full down to neck Y≈-0.04, roots kiss brim underside!)
  C(3, 298, 1.22, 0.05, 1.32, 1.24, 0.10, 0.24, -0.10, 0.10, 0.82, 0.09,  0.04, false),
  C(3, 270, 1.24, 0.06, 1.38, 1.28, 0.10, 0.22,  0.04, 0.10, 0.82, 0.08, -0.02, true),
  C(3, 242, 1.20, 0.05, 1.32, 1.24, 0.10, 0.24,  0.10, 0.10, 0.82, 0.09, -0.04, false),
  C(3, 212, 1.14, 0.05, 1.22, 1.16, 0.10, 0.24,  0.14, 0.10, 0.80, 0.10, -0.06, true),

  // Char RIGHT side (-X, tucked smoothly below lower drooping brim!)
  C(0, 184, 0.99, 0.05, 1.12, 0.90, 0.09, 0.22,  0.12, 0.09, 0.80, 0.10, -0.04, false),
  C(0, 152, 0.99, 0.05, 1.04, 0.64, 0.08, 0.16, -0.10, 0.09, 0.82, 0.09,  0.08, true),
  // Deep corner brow seals
  C(0, 108, 1.10, 0.03, 0.82, 0.39, 0.05, 0.06,  0.02, 0.07, 0.88, 0.04,  0.02, false),
  C(0,  72, 1.14, 0.03, 0.82, 0.41, 0.05, 0.06, -0.02, 0.07, 0.88, 0.04, -0.02, true),

  // ========================================================================
  // LAYER B: CHUNKY HERO SILHOUETTE (18 bold sweeping anime clumps!)
  // ========================================================================
  // --- FRONT BANGS (fluffy curved clumps landing just above eyes!) ---
  C(1, 128, 1.03, 0.11, 0.92, 0.46, 0.11, 0.20, -0.14, 0.07, 0.72, 0.12,  0.14, true),
  C(1, 106, 1.09, 0.12, 0.94, 0.42, 0.12, 0.18,  0.10, 0.07, 0.72, 0.13, -0.10, false),
  C(1,  86, 1.12, 0.13, 0.92, 0.46, 0.12, 0.19, -0.08, 0.07, 0.72, 0.14,  0.08, true),
  C(1,  64, 1.15, 0.12, 0.96, 0.46, 0.12, 0.22,  0.14, 0.07, 0.70, 0.14, -0.14, false),

  // --- CHAR LEFT SIDE (+X / viewer right in front view — big outward wing curls!) ---
  C(1,  40, 1.18, 0.13, 1.06, 0.64, 0.16, 0.42,  0.22, 0.06, 0.54, 0.27, -0.16, false),
  C(1,  18, 1.20, 0.14, 1.10, 0.78, 0.17, 0.46, -0.20, 0.06, 0.54, 0.28,  0.10, true),
  C(1, 354, 1.22, 0.13, 1.14, 0.94, 0.16, 0.36, -0.16, 0.07, 0.60, 0.20,  0.08, false),
  C(3, 326, 1.22, 0.12, 1.22, 1.18, 0.14, 0.32, -0.18, 0.08, 0.66, 0.16,  0.10, true),

  // --- BACK (chunky cascading white locks with thin red streaks down to neck, sealed to brim!) ---
  C(3, 298, 1.24, 0.12, 1.26, 1.26, 0.14, 0.30, -0.16, 0.08, 0.68, 0.15,  0.06, false),
  C(3, 274, 1.24, 0.13, 1.30, 1.30, 0.14, 0.28,  0.08, 0.08, 0.70, 0.14, -0.04, true),
  C(3, 250, 1.22, 0.12, 1.26, 1.26, 0.14, 0.30,  0.14, 0.08, 0.68, 0.15, -0.06, false),
  C(3, 222, 1.16, 0.12, 1.20, 1.18, 0.15, 0.32,  0.18, 0.08, 0.66, 0.17, -0.10, true),

  // --- CHAR RIGHT SIDE (-X / viewer left in front view — diagonal sweep under drooping brim!) ---
  C(1, 196, 1.00, 0.13, 1.10, 0.94, 0.16, 0.34,  0.16, 0.07, 0.58, 0.22, -0.10, false),
  C(1, 174, 0.98, 0.14, 1.08, 0.78, 0.16, 0.36,  0.16, 0.06, 0.56, 0.24, -0.12, true),
  C(1, 150, 0.99, 0.13, 1.02, 0.62, 0.15, 0.32, -0.14, 0.06, 0.58, 0.22,  0.14, false),

  // Extra asymmetric mid-layer fullness on upper temples & rear crown
  C(1,  50, 1.16, 0.16, 0.90, 0.44, 0.14, 0.26,  0.16, 0.05, 0.58, 0.20, -0.16, true),
  C(1, 118, 1.08, 0.16, 0.88, 0.42, 0.14, 0.24, -0.14, 0.05, 0.58, 0.18,  0.16, false),
  C(1, 286, 1.22, 0.15, 1.08, 0.80, 0.14, 0.28, -0.16, 0.06, 0.60, 0.18,  0.10, true),

  // ========================================================================
  // LAYER C: OUTER CURLED WING WISPS (12 proud playful flipped curls!)
  // ========================================================================
  // Front highlight flicks framing brow cleanly above eyes
  C(2, 114, 1.07, 0.19, 0.86, 0.40, 0.15, 0.26, -0.16, 0.04, 0.55, 0.22,  0.18, false),
  C(2,  92, 1.12, 0.20, 0.84, 0.40, 0.16, 0.24,  0.12, 0.04, 0.55, 0.22, -0.12, true),
  C(2,  68, 1.14, 0.19, 0.88, 0.44, 0.16, 0.28,  0.16, 0.04, 0.55, 0.23, -0.18, false),

  // Dramatic left (char +X / viewer right in Front!) flaring anime curls peeking out under brim!
  C(2,  36, 1.18, 0.21, 1.02, 0.62, 0.20, 0.50,  0.24, 0.04, 0.44, 0.36, -0.22, true),
  C(2,  10, 1.18, 0.22, 1.06, 0.72, 0.20, 0.50, -0.22, 0.04, 0.45, 0.34,  0.16, false),
  C(2, 336, 1.20, 0.20, 1.08, 0.88, 0.16, 0.36, -0.20, 0.05, 0.52, 0.26,  0.14, true),

  // Back outward splayed wing tips matching avatar_head_views.png Back (softer upward hook!)
  C(2, 306, 1.20, 0.19, 1.12, 0.96, 0.14, 0.32, -0.22, 0.05, 0.52, 0.24,  0.14, false),
  C(2, 266, 1.20, 0.18, 1.10, 0.94, 0.13, 0.24,  0.12, 0.06, 0.58, 0.18, -0.06, true),
  C(2, 232, 1.16, 0.19, 1.12, 0.96, 0.14, 0.32,  0.22, 0.05, 0.52, 0.24, -0.14, false),

  // Right (char -X / viewer left in Front!) tousled curls tucked cleanly under drooping brim!
  C(2, 198, 0.98, 0.21, 1.04, 0.78, 0.18, 0.42,  0.22, 0.04, 0.48, 0.30, -0.14, true),
  C(2, 170, 0.97, 0.21, 1.00, 0.64, 0.18, 0.42, -0.18, 0.04, 0.46, 0.32,  0.16, false),
  C(2, 142, 0.99, 0.20, 0.94, 0.52, 0.17, 0.34, -0.16, 0.04, 0.50, 0.28,  0.18, true),
];

export function buildHeroHair(): THREE.Group {
  const g = new THREE.Group();
  g.name = "heroHair";

  // 1) Solid white base cap underneath all cards (zero scalp / zero gaps!)
  const baseMat = new THREE.MeshStandardMaterial({
    color: "#eaebf2",
    roughness: 0.78,
    metalness: 0.02,
    side: THREE.DoubleSide,
  });
  const baseMesh = new THREE.Mesh(buildBaseCapGeo(), baseMat);
  baseMesh.castShadow = true;
  baseMesh.receiveShadow = true;
  g.add(baseMesh);

  // 2) Bucket & merge 44 wide, chunky, flipped curved alphaTest hair cards into 4 fast meshes!
  const mats = getCardMaterials();
  const buckets: THREE.BufferGeometry[][] = [[], [], [], []];
  for (const spec of HERO_CARDS) {
    buckets[spec.tex].push(buildHairCardGeo(spec));
  }
  for (let i = 0; i < 4; i++) {
    if (buckets[i].length === 0) continue;
    const mesh = new THREE.Mesh(mergeGeos(buckets[i]), mats[i]);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    g.add(mesh);
  }

  return g;
}
