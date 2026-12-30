// Procedural high-resolution Canvas2D textures for the hero character.
// All details match assets/characters/hero/reference/* with no external image files.
import * as THREE from "three";
import { drawFace, EXPRESSIONS, faceKey, type FaceOpts, type Mouth } from "../../../src/engine/avatar/faces";
import { HERO_COLORS } from "./heroDef";

const cache = new Map<string, THREE.CanvasTexture>();

function makeTex(
  key: string,
  w: number,
  h: number,
  draw: (g: CanvasRenderingContext2D, w: number, h: number) => void,
  opts?: { repeat?: [number, number]; srgb?: boolean },
): THREE.CanvasTexture {
  const existing = cache.get(key);
  if (existing) return existing;
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const g = c.getContext("2d")!;
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = opts?.srgb === false ? THREE.NoColorSpace : THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (opts?.repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(...opts.repeat);
  }
  cache.set(key, t);
  return t;
}

const strokePoly = (g: CanvasRenderingContext2D, pts: [number, number][], close = false) => {
  g.beginPath();
  pts.forEach(([x, y], i) => (i === 0 ? g.moveTo(x, y) : g.lineTo(x, y)));
  if (close) g.closePath();
};

const fillFold = (
  g: CanvasRenderingContext2D,
  S: number,
  pts: [number, number][],
  fill: string = HERO_COLORS.jacketShade,
  stroke: string = HERO_COLORS.jacketSeam,
  lw = 0.006,
) => {
  strokePoly(
    g,
    pts.map(([x, y]) => [x * S, y * S]),
    true,
  );
  g.fillStyle = fill;
  g.fill();
  if (lw > 0) {
    g.strokeStyle = stroke;
    g.lineWidth = lw * S;
    g.lineJoin = "round";
    g.lineCap = "round";
    g.stroke();
  }
};

/** Helper: paint a soft feathered fabric fold shadow/highlight ribbon (no hard cartoon ink outlines!). */
function softRibbon(
  g: CanvasRenderingContext2D,
  pts: [number, number][],
  width: number,
  color: string,
  blur: number,
) {
  g.save();
  g.filter = `blur(${blur}px)`;
  g.strokeStyle = color;
  g.lineWidth = width;
  g.lineCap = "round";
  g.lineJoin = "round";
  strokePoly(g, pts, false);
  g.stroke();
  g.restore();
}

/** Front of the hero's white high-collar asymmetrical anime jacket with soft blue-grey folds (no harsh polygon outlines). */
export function heroTorsoFront(): THREE.CanvasTexture {
  return makeTex("hero_tf_v4", 512, 512, (g, S) => {
    const P = (v: number) => v * S;

    // Soft off-white cloth base
    const base = g.createLinearGradient(0, 0, 0, S);
    base.addColorStop(0.0, "#f5f7fb");
    base.addColorStop(0.55, "#edf1f7");
    base.addColorStop(0.92, "#dce5ef");
    base.addColorStop(1.0, "#c8d5e3");
    g.fillStyle = base;
    g.fillRect(0, 0, S, S);

    // Subtle soft cool side drape shading on both flanks (viewer left & large right flank)
    const rFlank = g.createRadialGradient(P(0.92), P(0.68), P(0.06), P(0.90), P(0.68), P(0.46));
    rFlank.addColorStop(0.0, "rgba(154,178,204,0.44)");
    rFlank.addColorStop(0.55, "rgba(176,196,216,0.20)");
    rFlank.addColorStop(1.0, "rgba(176,196,216,0.0)");
    g.fillStyle = rFlank;
    g.fillRect(0, 0, S, S);

    const lFlank = g.createRadialGradient(P(0.04), P(0.64), P(0.02), P(0.08), P(0.64), P(0.28));
    lFlank.addColorStop(0.0, "rgba(162,184,208,0.34)");
    lFlank.addColorStop(1.0, "rgba(162,184,208,0.0)");
    g.fillStyle = lFlank;
    g.fillRect(0, 0, S, S);

    // Soft natural center-chest drape folds (matching avatar_front.jpg)
    softRibbon(g, [[P(0.20), P(0.40)], [P(0.44), P(0.55)], [P(0.66), P(0.47)]], P(0.072), "rgba(142,168,196,0.56)", 10);
    softRibbon(g, [[P(0.22), P(0.44)], [P(0.44), P(0.58)], [P(0.62), P(0.50)]], P(0.016), "rgba(86,108,134,0.32)", 3);

    // Soft diagonal lower-torso swoops toward side-closing overlap seam
    softRibbon(g, [[P(0.20), P(0.73)], [P(0.48), P(0.84)], [P(0.72), P(0.78)]], P(0.082), "rgba(138,164,192,0.58)", 12);
    softRibbon(g, [[P(0.22), P(0.78)], [P(0.48), P(0.86)], [P(0.74), P(0.82)]], P(0.015), "rgba(80,102,128,0.30)", 3);

    // Soft mid-right rib fold shadow
    softRibbon(g, [[P(0.56), P(0.68)], [P(0.84), P(0.63)], [P(0.95), P(0.72)]], P(0.068), "rgba(136,162,190,0.48)", 10);

    // Subtle sunlit upper-chest fabric puff highlight
    const chestHi = g.createRadialGradient(P(0.44), P(0.24), P(0.02), P(0.44), P(0.28), P(0.32));
    chestHi.addColorStop(0.0, "rgba(255,255,255,0.46)");
    chestHi.addColorStop(1.0, "rgba(255,255,255,0.0)");
    g.fillStyle = chestHi;
    g.fillRect(0, 0, S, S * 0.65);

    // Delicate soft shade beneath standing collar & lapel flap
    const neckSh = g.createRadialGradient(P(0.50), P(0.0), P(0.04), P(0.50), P(0.04), P(0.30));
    neckSh.addColorStop(0.0, "rgba(116,138,162,0.32)");
    neckSh.addColorStop(1.0, "rgba(116,138,162,0.0)");
    g.fillStyle = neckSh;
    g.fillRect(0, 0, S, P(0.24));

    // Asymmetrical side-closing overlap seam (soft drop shadow + fine double stitching!)
    softRibbon(g, [[P(0.50), P(0.0)], [P(0.745), P(0.145)], [P(0.725), P(0.95)]], P(0.026), "rgba(130,152,176,0.32)", 5);
    g.strokeStyle = "rgba(92,110,130,0.68)";
    g.lineWidth = P(0.006);
    g.lineJoin = "round";
    g.beginPath();
    g.moveTo(P(0.50), 0);
    g.lineTo(P(0.745), P(0.145));
    g.lineTo(P(0.725), P(0.95));
    g.stroke();

    g.strokeStyle = "rgba(130,148,166,0.45)";
    g.lineWidth = P(0.0038);
    g.beginPath();
    g.moveTo(P(0.525), 0);
    g.lineTo(P(0.770), P(0.150));
    g.lineTo(P(0.750), P(0.95));
    g.stroke();

    // Soft loose hem overhang shade at bottom
    const hemG = g.createLinearGradient(0, P(0.87), 0, P(0.955));
    hemG.addColorStop(0.0, "rgba(218,228,238,0.0)");
    hemG.addColorStop(0.45, "rgba(164,186,208,0.48)");
    hemG.addColorStop(1.0, "rgba(116,136,158,0.52)");
    g.fillStyle = hemG;
    g.fillRect(0, P(0.87), S, P(0.085));

    // Clean lower white waistband sliver + tiny black belt loops
    g.fillStyle = "#e8eef5";
    g.fillRect(0, P(0.95), S, P(0.05));
    g.fillStyle = "#191c24";
    for (const lx of [0.06, 0.24, 0.44, 0.62, 0.80]) {
      g.fillRect(P(lx), P(0.955), P(0.04), P(0.045));
    }

    // Subtle painted button under raised 3D gold button
    const bx = P(0.74), by = P(0.17);
    g.fillStyle = HERO_COLORS.buttonGoldDark;
    g.beginPath();
    g.arc(bx, by, P(0.025), 0, Math.PI * 2);
    g.fill();
    g.fillStyle = HERO_COLORS.buttonGold;
    g.beginPath();
    g.arc(bx - P(0.004), by - P(0.004), P(0.018), 0, Math.PI * 2);
    g.fill();
  });
}

/** Back of the hero's white jacket with soft diffused blue-grey fabric shading (matching avatar_back.jpg). */
export function heroTorsoBack(): THREE.CanvasTexture {
  return makeTex("hero_tb_v4", 512, 512, (g, S) => {
    const P = (v: number) => v * S;
    const base = g.createLinearGradient(0, 0, 0, S);
    base.addColorStop(0.0, "#f5f7fb");
    base.addColorStop(0.60, "#ecf0f6");
    base.addColorStop(0.94, "#d6e0ec");
    base.addColorStop(1.0, "#c2d0e0");
    g.fillStyle = base;
    g.fillRect(0, 0, S, S);

    // Soft diffused side-back shade envelopes
    const lS = g.createRadialGradient(P(0.06), P(0.58), P(0.04), P(0.10), P(0.58), P(0.36));
    lS.addColorStop(0.0, "rgba(156,180,204,0.40)");
    lS.addColorStop(1.0, "rgba(156,180,204,0.0)");
    g.fillStyle = lS;
    g.fillRect(0, 0, S, S);

    const rS = g.createRadialGradient(P(0.94), P(0.62), P(0.04), P(0.90), P(0.62), P(0.34));
    rS.addColorStop(0.0, "rgba(156,180,204,0.38)");
    rS.addColorStop(1.0, "rgba(156,180,204,0.0)");
    g.fillStyle = rS;
    g.fillRect(0, 0, S, S);

    // Soft sweeping diagonal folds matching avatar_back.jpg
    softRibbon(g, [[P(0.30), P(0.62)], [P(0.52), P(0.56)], [P(0.66), P(0.72)]], P(0.075), "rgba(152,176,202,0.44)", 12);
    softRibbon(g, [[P(0.24), P(0.78)], [P(0.52), P(0.84)], [P(0.76), P(0.74)]], P(0.055), "rgba(148,172,198,0.36)", 10);
    softRibbon(g, [[P(0.28), P(0.20)], [P(0.42), P(0.14)]], P(0.036), "rgba(158,180,204,0.32)", 8);

    // Delicate subtle crease troughs (low opacity, no hard ink lines!)
    softRibbon(g, [[P(0.34), P(0.64)], [P(0.52), P(0.59)], [P(0.62), P(0.70)]], P(0.012), "rgba(92,114,138,0.22)", 3);

    // Soft lower hem shade
    const hemG = g.createLinearGradient(0, P(0.88), 0, S);
    hemG.addColorStop(0.0, "rgba(190,206,222,0.0)");
    hemG.addColorStop(1.0, "rgba(128,150,174,0.46)");
    g.fillStyle = hemG;
    g.fillRect(0, P(0.88), S, P(0.12));
  });
}

/** Torso side texture with smooth blue-grey shading. */
export function heroTorsoSide(): THREE.CanvasTexture {
  return makeTex("hero_ts_v4", 256, 256, (g, S) => {
    const bg = g.createLinearGradient(0, 0, 0, S);
    bg.addColorStop(0.0, "#f2f5fa");
    bg.addColorStop(0.65, "#e6ecf4");
    bg.addColorStop(0.92, "#cbd8e6");
    bg.addColorStop(1.0, "#b8c7d8");
    g.fillStyle = bg;
    g.fillRect(0, 0, S, S);
  });
}

/** Puffy white sleeve with soft blue-grey elbow drape shading (matching avatar_front/side). */
export function heroArmSide(face: "front" | "side" | "back", flipX = false): THREE.CanvasTexture {
  return makeTex(`hero_arm_v6_${face}_${flipX ? "m" : "n"}`, 256, 512, (g, W, H) => {
    if (flipX) {
      g.translate(W, 0);
      g.scale(-1, 1);
    }
    const cuffY = H;

    // Soft white puffy sleeve cloth (tan hand is its own beveled 3D mesh below the rolled cuff!)
    const cloth = g.createLinearGradient(0, 0, 0, cuffY);
    cloth.addColorStop(0.0, "#f6f8fc");
    cloth.addColorStop(0.58, "#eef2f8");
    cloth.addColorStop(0.88, "#d5e0ec");
    cloth.addColorStop(1.0, "#c2d0e0");
    g.fillStyle = cloth;
    g.fillRect(0, 0, W, cuffY);

    if (face === "front" || face === "back") {
      // Soft airbrushed inner-arm blue-grey sleeve puff & elbow drape folds (zero harsh outline triangles!)
      const sh = g.createRadialGradient(W * 0.22, H * 0.58, W * 0.04, W * 0.24, H * 0.58, W * 0.52);
      sh.addColorStop(0.0, "rgba(148,174,200,0.52)");
      sh.addColorStop(0.65, "rgba(168,190,212,0.22)");
      sh.addColorStop(1.0, "rgba(168,190,212,0.0)");
      g.fillStyle = sh;
      g.fillRect(0, 0, W, cuffY);

      softRibbon(g, [[W * 0.08, H * 0.44], [W * 0.38, H * 0.50], [W * 0.64, H * 0.45]], 18, "rgba(144,170,196,0.36)", 9);
      softRibbon(g, [[W * 0.06, H * 0.64], [W * 0.38, H * 0.62], [W * 0.68, H * 0.69]], 20, "rgba(138,164,190,0.40)", 10);
      softRibbon(g, [[W * 0.12, H * 0.52], [W * 0.40, H * 0.55], [W * 0.64, H * 0.47]], 3.5, "rgba(88,110,134,0.22)", 2);
      softRibbon(g, [[W * 0.10, H * 0.67], [W * 0.36, H * 0.64], [W * 0.64, H * 0.71]], 3.5, "rgba(88,110,134,0.22)", 2);

      // Soft puffy white forearm highlight
      const hi = g.createRadialGradient(W * 0.66, H * 0.38, W * 0.04, W * 0.66, H * 0.42, W * 0.42);
      hi.addColorStop(0.0, "rgba(255,255,255,0.42)");
      hi.addColorStop(1.0, "rgba(255,255,255,0.0)");
      g.fillStyle = hi;
      g.fillRect(0, 0, W, cuffY);
    } else {
      const sideSh = g.createLinearGradient(0, H * 0.45, 0, cuffY);
      sideSh.addColorStop(0.0, "rgba(170,190,212,0.0)");
      sideSh.addColorStop(1.0, "rgba(146,170,196,0.38)");
      g.fillStyle = sideSh;
      g.fillRect(0, H * 0.45, W, cuffY - H * 0.45);
    }

    // Soft rolled cuff shadow line
    const cuffSh = g.createLinearGradient(0, cuffY - H * 0.06, 0, cuffY);
    cuffSh.addColorStop(0.0, "rgba(220,230,240,0.0)");
    cuffSh.addColorStop(0.6, "rgba(156,178,200,0.45)");
    cuffSh.addColorStop(1.0, "rgba(102,124,148,0.52)");
    g.fillStyle = cuffSh;
    g.fillRect(0, cuffY - H * 0.06, W, H * 0.06);
  });
}

/** Baggy charcoal-black pants with soft painted thigh/knee folds & clean white sneaker finish. */
export function heroLegSide(face: "front" | "back" | "outer" | "inner", side: "L" | "R"): THREE.CanvasTexture {
  return makeTex(`hero_leg_v3_${face}_${side}`, 256, 512, (g, W, H) => {
    const shoeY = H;

    // Rich deep charcoal-black baggy fabric base (never flat pure #000000!)
    const pg = g.createLinearGradient(0, 0, 0, shoeY);
    pg.addColorStop(0.0, "#1d212b");
    pg.addColorStop(0.35, "#232835");
    pg.addColorStop(0.75, "#191c25");
    pg.addColorStop(1.0, "#11131a");
    g.fillStyle = pg;
    g.fillRect(0, 0, W, shoeY);

    if (face === "front") {
      // Soft knee/thigh volume highlight
      const hi = g.createRadialGradient(W * 0.48, H * 0.36, 0, W * 0.48, H * 0.38, W * 0.48);
      hi.addColorStop(0.0, "rgba(88,98,124,0.28)");
      hi.addColorStop(1.0, "rgba(88,98,124,0.0)");
      g.fillStyle = hi;
      g.fillRect(0, 0, W, shoeY);

      const dir = side === "L" ? 1 : -1;
      const inX = side === "L" ? W * 0.08 : W * 0.92;
      const outX = side === "L" ? W * 0.88 : W * 0.12;
      // Soft draped thigh & knee fabric troughs (subtle dark shadows, rounded edges!)
      softRibbon(g, [[inX, H * 0.25], [W * 0.50, H * 0.34], [outX, H * 0.22]], 22, "rgba(8,10,15,0.68)", 8);
      softRibbon(g, [[W * 0.14, H * 0.56], [W * 0.50, H * 0.65], [W * 0.86, H * 0.55]], 24, "rgba(6,8,12,0.72)", 9);
      softRibbon(g, [[W * 0.20, H * 0.78], [W * 0.52, H * 0.84], [W * 0.82, H * 0.77]], 18, "rgba(6,8,12,0.62)", 8);
      softRibbon(g, [[W * 0.24, H * 0.48], [W * 0.50, H * 0.54], [W * 0.78, H * 0.47]], 14, "rgba(96,108,136,0.18)", 10);
      void dir;

      // Subtle white belt loop peek at top inner waist
      g.fillStyle = HERO_COLORS.sashWhite;
      g.fillRect(side === "L" ? 0 : W * 0.82, 0, W * 0.18, H * 0.032);
    } else if (face === "back") {
      softRibbon(g, [[W * 0.14, H * 0.48], [W * 0.50, H * 0.56], [W * 0.86, H * 0.48]], 22, "rgba(7,9,13,0.65)", 9);
      softRibbon(g, [[W * 0.18, H * 0.72], [W * 0.50, H * 0.79], [W * 0.82, H * 0.70]], 18, "rgba(7,9,13,0.58)", 8);
    } else {
      softRibbon(g, [[W * 0.12, H * 0.58], [W * 0.50, H * 0.66], [W * 0.88, H * 0.56]], 20, "rgba(7,9,13,0.62)", 9);
      softRibbon(g, [[W * 0.18, H * 0.78], [W * 0.50, H * 0.84], [W * 0.86, H * 0.76]], 16, "rgba(7,9,13,0.54)", 8);
    }

    // Soft darker bunched ankle cuff shading right above the 3D white sneaker
    const hemSh = g.createLinearGradient(0, H * 0.90, 0, H);
    hemSh.addColorStop(0.0, "rgba(10,12,18,0.0)");
    hemSh.addColorStop(1.0, "rgba(4,5,8,0.65)");
    g.fillStyle = hemSh;
    g.fillRect(0, H * 0.90, W, H * 0.10);
  });
}

/** Hat fabric texture with soft sculpted fedora folds & cool blue-grey crown shading matching avatar_head_views.png. */
export function heroHatTexture(): THREE.CanvasTexture {
  return makeTex("hero_hat_v4", 512, 512, (g, S) => {
    g.fillStyle = "#f4f5f8";
    g.fillRect(0, 0, S, S);
    // Soft overall vertical crown gradient (brighter top peak, soft cool shade near band)
    const vg = g.createLinearGradient(0, 0, 0, S);
    vg.addColorStop(0, "rgba(182,190,208,0.40)");
    vg.addColorStop(0.28, "rgba(218,224,236,0.18)");
    vg.addColorStop(0.58, "rgba(255,255,255,0.34)");
    vg.addColorStop(0.84, "rgba(186,195,212,0.32)");
    vg.addColorStop(1, "rgba(164,174,194,0.42)");
    g.fillStyle = vg;
    g.fillRect(0, 0, S, S);

    // Subtle soft diagonal draped fabric creases around crown matching avatar_head_views.png
    const drawCrease = (x0: number, y0: number, x1: number, y1: number, r: number, alpha: number) => {
      const mx = (x0 + x1) * 0.5;
      const my = (y0 + y1) * 0.5;
      const gr = g.createRadialGradient(mx * S, my * S, 0, mx * S, my * S, r * S);
      gr.addColorStop(0, `rgba(130,140,162,${alpha})`);
      gr.addColorStop(1, "rgba(130,140,162,0)");
      g.fillStyle = gr;
      g.fillRect(0, 0, S, S);
    };
    drawCrease(0.18, 0.45, 0.34, 0.65, 0.24, 0.28);
    drawCrease(0.42, 0.28, 0.58, 0.55, 0.28, 0.24);
    drawCrease(0.68, 0.40, 0.85, 0.68, 0.26, 0.26);
    drawCrease(0.05, 0.30, 0.20, 0.52, 0.20, 0.22);

    // Very faint crisp cloth highlight ridge across mid crown
    const hi = g.createLinearGradient(0, S * 0.22, S, S * 0.62);
    hi.addColorStop(0, "rgba(255,255,255,0)");
    hi.addColorStop(0.5, "rgba(255,255,255,0.22)");
    hi.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = hi;
    g.fillRect(0, 0, S, S);
  });
}

/** Dedicated crown fabric texture with seamless periodic side shading & soft painted fedora folds. */
export function heroCrownTexture(): THREE.CanvasTexture {
  return makeTex("hero_crown_v6", 512, 512, (g, S) => {
    g.fillStyle = "#f4f5f9";
    g.fillRect(0, 0, S, S);

    // Smooth vertical gradient: cool shade tucked above red ribbon, bright sculpted shoulder ridge, subtle flat-top shade
    const vg = g.createLinearGradient(0, 0, 0, S);
    vg.addColorStop(0.0, "#d7dce8"); // top crease shading
    vg.addColorStop(0.14, "#fbfcfe"); // crisp upper shoulder highlight
    vg.addColorStop(0.28, "#d8dee9"); // subtle side wall fold under shoulder
    vg.addColorStop(0.58, "#f0f2f7"); // slanted wall plane
    vg.addColorStop(0.86, "#ccd4e2"); // deep shade behind red ribbon
    vg.addColorStop(1.0, "#b8c1d4");
    g.fillStyle = vg;
    g.fillRect(0, 0, S, S);

    // Seamless periodic horizontal facet modulation (identical at u = 0 and u = 1 -> ZERO vertical seam!)
    for (let x = 0; x < S; x += 2) {
      const th = (x / S) * Math.PI * 2;
      const shade = 0.085 * (0.5 - 0.5 * Math.cos(th * 4 + 0.55)) + 0.045 * (0.5 - 0.5 * Math.cos(th * 2 - 0.3));
      g.fillStyle = `rgba(110,122,150,${shade.toFixed(3)})`;
      g.fillRect(x, S * 0.12, 2, S * 0.88);
    }

    // Soft blurred radial crease shadows (wrapped horizontally so no edge clips at seam)
    const softFold = (u: number, v: number, rx: number, ry: number, alpha: number) => {
      for (const shift of [-1, 0, 1]) {
        const cx = (u + shift) * S;
        const cy = v * S;
        if (cx + rx * S < 0 || cx - rx * S > S) continue;
        g.save();
        g.translate(cx, cy);
        g.scale(rx, ry);
        const rg = g.createRadialGradient(0, 0, 0, 0, 0, S);
        rg.addColorStop(0, `rgba(116,126,154,${alpha})`);
        rg.addColorStop(1, "rgba(116,126,154,0)");
        g.fillStyle = rg;
        g.beginPath();
        g.arc(0, 0, S, 0, Math.PI * 2);
        g.fill();
        g.restore();
      }
    };
    softFold(0.14, 0.56, 0.12, 0.34, 0.24); // front-left angled crease
    softFold(0.36, 0.48, 0.10, 0.32, 0.20); // front-right pinch shadow
    softFold(0.60, 0.56, 0.13, 0.34, 0.24); // right-rear side hollow
    softFold(0.84, 0.52, 0.12, 0.32, 0.22); // back facet shadow
  });
}

/** Textured satin bow ribbon tail (deep burgundy folds fading sharply into crisp ruffled white tip). */
export function heroBowTailTexture(): THREE.CanvasTexture {
  return makeTex("hero_bow_tail_v4", 256, 256, (g, W, H) => {
    // Rich satin burgundy base across top 74%, crisp off-white ruffled border across bottom 26%
    const gr = g.createLinearGradient(0, 0, 0, H);
    gr.addColorStop(0, "#240309");
    gr.addColorStop(0.24, "#590b17");
    gr.addColorStop(0.54, "#7c1626");
    gr.addColorStop(0.73, "#490913");
    gr.addColorStop(0.79, "#f3f3f6");
    gr.addColorStop(1, "#fafbfd");
    g.fillStyle = gr;
    g.fillRect(0, 0, W, H);

    // Satin vertical fold streaks (gives lush pleated sheen!)
    const sg = g.createLinearGradient(0, 0, W, 0);
    sg.addColorStop(0, "rgba(0,0,0,0.34)");
    sg.addColorStop(0.22, "rgba(255,220,228,0.28)");
    sg.addColorStop(0.46, "rgba(18,0,4,0.40)");
    sg.addColorStop(0.68, "rgba(255,215,224,0.26)");
    sg.addColorStop(0.86, "rgba(18,0,4,0.28)");
    sg.addColorStop(1, "rgba(0,0,0,0.22)");
    g.fillStyle = sg;
    g.fillRect(0, 0, W, H * 0.77);

    // Slight soft scalloped shadow line right where red meets white border
    g.fillStyle = "rgba(180,184,198,0.28)";
    g.fillRect(0, H * 0.77, W, H * 0.03);
  });
}

/** Silver-grey metallic medallion with dotted dark-burgundy border matching z_sider_ornaments.png. */
export function heroMedallionTexture(): THREE.CanvasTexture {
  return makeTex("hero_medallion_v4", 256, 256, (g, S) => {
    const c = S / 2;
    g.fillStyle = "#5c606c";
    g.fillRect(0, 0, S, S);
    const rg = g.createRadialGradient(c - 18, c - 18, 6, c, c, c);
    rg.addColorStop(0, "#eff1f6");
    rg.addColorStop(0.42, "#b6bac6");
    rg.addColorStop(0.76, "#696d7b");
    rg.addColorStop(1, "#3b3e48");
    g.fillStyle = rg;
    g.beginPath();
    g.arc(c, c, c, 0, Math.PI * 2);
    g.fill();

    // Subtle delicate "A"-like filigree center shadow matching reference disc
    g.strokeStyle = "rgba(52,48,58,0.26)";
    g.lineWidth = 5;
    g.lineCap = "round";
    g.beginPath();
    g.moveTo(c - 18, c + 24);
    g.lineTo(c + 4, c - 26);
    g.lineTo(c + 18, c + 24);
    g.moveTo(c - 10, c + 4);
    g.lineTo(c + 14, c + 4);
    g.stroke();

    // Ring of dark-burgundy oval dots around perimeter matching z_sider_ornaments.png!
    const dotCount = 16;
    g.fillStyle = "#480b16";
    for (let i = 0; i < dotCount; i++) {
      const a = (i / dotCount) * Math.PI * 2;
      const dx = c + Math.cos(a) * c * 0.78;
      const dy = c + Math.sin(a) * c * 0.78;
      g.save();
      g.translate(dx, dy);
      g.rotate(a);
      g.beginPath();
      g.ellipse(0, 0, 12, 7.5, 0, 0, Math.PI * 2);
      g.fill();
      g.restore();
    }

    // Dark burgundy rim border
    g.strokeStyle = "#3a0811";
    g.lineWidth = 10;
    g.beginPath();
    g.arc(c, c, c - 5, 0, Math.PI * 2);
    g.stroke();
  });
}

/** Natural wispy anime hair strand texture: white-dominant with thin longitudinal dark-red streaks matching zoom_hair_back.png. */
export function heroHairStrandTexture(variant: "white" | "redTip" | "heavyRed"): THREE.CanvasTexture {
  return makeTex(`hero_hair_v3_${variant}`, 128, 256, (g, W, H) => {
    const gr = g.createLinearGradient(0, 0, 0, H);
    if (variant === "white") {
      gr.addColorStop(0, "#eff0f4");
      gr.addColorStop(0.50, "#fafafc");
      gr.addColorStop(0.88, "#f0eff4");
      gr.addColorStop(1, "#e2dee6");
      g.fillStyle = gr;
      g.fillRect(0, 0, W, H);
      // Soft hair fiber sheen lines
      g.strokeStyle = "rgba(176,180,196,0.34)";
      g.lineWidth = 2;
      for (const x of [0.16, 0.34, 0.52, 0.70, 0.86]) {
        g.beginPath();
        g.moveTo(x * W, 0);
        g.lineTo(x * W, H);
        g.stroke();
      }
      // One ultra-subtle rosy wisp near tip on some strands
      const tip = g.createLinearGradient(0, H * 0.72, 0, H);
      tip.addColorStop(0, "rgba(140,42,58,0)");
      tip.addColorStop(1, "rgba(110,22,36,0.20)");
      g.fillStyle = tip;
      g.fillRect(W * 0.44, H * 0.72, W * 0.14, H * 0.28);
      return;
    }

    // Both redTip and heavyRed keep a crisp bright WHITE base with delicate painted dark-red streaks running along the lock!
    g.fillStyle = "#f7f7fa";
    g.fillRect(0, 0, W, H);
    const baseShade = g.createLinearGradient(0, 0, 0, H);
    baseShade.addColorStop(0, "rgba(220,222,232,0.35)");
    baseShade.addColorStop(0.45, "rgba(255,255,255,0)");
    baseShade.addColorStop(1, "rgba(120,28,42,0.18)");
    g.fillStyle = baseShade;
    g.fillRect(0, 0, W, H);

    // Thin tapered longitudinal crimson streaks (matching zoom_hair_back.png & zoom_hair_side_l.png)
    const drawStreak = (x0: number, w0: number, yStart: number, color: string, alpha: number) => {
      const sg = g.createLinearGradient(0, H * yStart, 0, H);
      sg.addColorStop(0, "rgba(145,58,72,0)");
      sg.addColorStop(0.28, color);
      sg.addColorStop(1, "#3b060f");
      g.save();
      g.globalAlpha = alpha;
      g.fillStyle = sg;
      g.beginPath();
      g.moveTo(W * (x0 - w0 * 0.22), H * yStart);
      g.lineTo(W * (x0 + w0 * 0.22), H * yStart);
      g.quadraticCurveTo(W * (x0 + w0 * 0.65), H * 0.65, W * (x0 + w0 * 0.18), H);
      g.lineTo(W * (x0 - w0 * 0.18), H);
      g.quadraticCurveTo(W * (x0 - w0 * 0.65), H * 0.65, W * (x0 - w0 * 0.22), H * yStart);
      g.closePath();
      g.fill();
      g.restore();
    };

    if (variant === "redTip") {
      drawStreak(0.28, 0.13, 0.28, "#7e1d2d", 0.78);
      drawStreak(0.56, 0.18, 0.20, "#681220", 0.88);
      drawStreak(0.78, 0.10, 0.42, "#8f2c3c", 0.66);
      // Crisp white highlight ribbons slicing through the red
      g.fillStyle = "rgba(255,255,255,0.68)";
      g.fillRect(W * 0.42, 0, W * 0.06, H * 0.90);
    } else {
      // Richer multi-streak strand for bold accent locks (still airy with visible white fibers!)
      drawStreak(0.20, 0.16, 0.12, "#6c1422", 0.85);
      drawStreak(0.48, 0.22, 0.05, "#590d1a", 0.94);
      drawStreak(0.76, 0.16, 0.18, "#771828", 0.82);
      g.fillStyle = "rgba(255,255,255,0.72)";
      g.fillRect(W * 0.34, 0, W * 0.06, H * 0.86);
      g.fillRect(W * 0.62, 0, W * 0.05, H * 0.80);
    }
  });
}

/**
 * Exact copy of the hero's reference face (zoom_eyes_bangs.png):
 * Flatter, wider half-closed eyes with a heavy straight upper lid line, smaller solid dark round pupils,
 * generous outer white sclera, bored unimpressed gaze, double-lined outer lower lash, tiny frown mouth,
 * and neat tiny U-shaped cheek mark under character's left eye.
 */
function drawHeroDefaultFace(g: CanvasRenderingContext2D, S: number, opts: FaceOpts = {}) {
  const P = (u: number) => u * S;
  const ink = HERO_COLORS.ink;
  const [lx, ly] = opts.look ?? [0, 0];

  // Very subtle warm skin depth on cheeks
  for (const cx of [0.22, 0.78]) {
    const bl = g.createRadialGradient(P(cx), P(0.68), 0, P(cx), P(0.68), P(0.14));
    bl.addColorStop(0, "rgba(166,86,54,0.14)");
    bl.addColorStop(1, "rgba(166,86,54,0)");
    g.fillStyle = bl;
    g.fillRect(P(cx - 0.14), P(0.54), P(0.28), P(0.28));
  }

  // Reworked bored, sleepy eyes matched directly to avatar_head_views.png front view:
  // large solid black pupils filling most of each eye, heavy nearly-straight upper lid line
  // with a thin crease above, subtle cool shadow under the top lid, and sleepy rounded lower rims.
  const ex = [0.292, 0.708];
  const ey = 0.514;
  const rx = 0.160;
  const ry = 0.098; // calmer bored/sleepy rounded curve with clean gap above cheek mark

  ex.forEach((cx, i) => {
    const side = i === 0 ? -1 : 1; // -1 viewer left (char right), +1 viewer right (char left)
    // Calm level/barely-drooped sleepy tilt (NOT inward angry!)
    const tiltRad = side * 0.018;
    g.save();
    g.translate(P(cx), P(ey));
    g.rotate(tiltRad);

    // Thin upper eyelid crease hovering gently above the lid (visible in ref_eyes_zoom.png)
    const drawCrease = (yOff: number) => {
      g.strokeStyle = "rgba(38, 22, 16, 0.58)";
      g.lineWidth = P(0.010);
      g.lineCap = "round";
      g.beginPath();
      g.moveTo(P(-rx * 0.76), P(yOff - 0.003));
      g.quadraticCurveTo(0, P(yOff - 0.015), P(rx * 0.76), P(yOff + 0.002));
      g.stroke();
    };

    if (opts.blink) {
      drawCrease(-0.030);
      g.strokeStyle = ink;
      g.lineWidth = P(0.029);
      g.lineCap = "round";
      g.beginPath();
      g.moveTo(P(-rx * 0.94), P(0.012));
      g.quadraticCurveTo(0, P(0.026), P(rx * 0.94), P(0.010));
      g.stroke();
      g.restore();
      return;
    }

    const topY = -0.044;
    const eyePath = () => {
      g.beginPath();
      g.moveTo(P(-rx), P(topY));
      g.lineTo(P(rx), P(topY));
      // Rounded lower bowl hugging the large black pupil
      g.bezierCurveTo(P(rx * 0.96), P(ry * 0.76), P(rx * 0.48), P(ry), 0, P(ry));
      g.bezierCurveTo(P(-rx * 0.48), P(ry), P(-rx * 0.96), P(ry * 0.76), P(-rx), P(topY));
      g.closePath();
    };

    g.save();
    eyePath();
    // Subtle cool upper-lid shading across the small white sclera wedges at the sides
    const sclGrad = g.createLinearGradient(0, P(topY), 0, P(ry));
    sclGrad.addColorStop(0.0, "#c8cdd8");
    sclGrad.addColorStop(0.32, "#ebedf3");
    sclGrad.addColorStop(1.0, "#f7f8fb");
    g.fillStyle = sclGrad;
    g.fill();
    g.clip();

    // Large solid black pupil filling most of the eye, cut cleanly flat by the heavy upper lid
    const ix = -side * 0.016 + lx * 0.28;
    const iy = 0.014 + ly * 0.20;
    g.fillStyle = "#080607";
    g.beginPath();
    g.ellipse(P(ix), P(iy), P(0.098), P(0.088), 0, 0, Math.PI * 2);
    g.fill();
    g.restore();

    // Clean curved lower eyelid rim
    g.strokeStyle = "#18100d";
    g.lineWidth = P(0.016);
    g.lineCap = "round";
    g.beginPath();
    g.moveTo(P(-rx * 0.95), P(topY + 0.020));
    g.bezierCurveTo(P(-rx * 0.88), P(ry * 0.76), P(-rx * 0.45), P(ry), 0, P(ry));
    g.bezierCurveTo(P(rx * 0.45), P(ry), P(rx * 0.88), P(ry * 0.76), P(rx * 0.95), P(topY + 0.020));
    g.stroke();

    // Subtle delicate sweeping under-eye lash flick at outer corner (bored/sleepy softness)
    g.strokeStyle = "rgba(42, 24, 16, 0.56)";
    g.lineWidth = P(0.0085);
    g.beginPath();
    g.moveTo(P(-side * rx * 0.08), P(ry * 1.15));
    g.quadraticCurveTo(P(side * rx * 0.54), P(ry * 1.16), P(side * rx * 1.02), P(ry * 0.36));
    g.stroke();

    // Thin upper eyelid crease just above the heavy top lid
    drawCrease(topY - 0.036);

    // Heavy nearly-straight upper eyelid bar cutting sharply across the top of the large pupil
    g.strokeStyle = ink;
    g.lineWidth = P(0.036);
    g.lineCap = "round";
    g.beginPath();
    g.moveTo(P(-rx - 0.012), P(topY + 0.001));
    g.quadraticCurveTo(0, P(topY - 0.007), P(rx + 0.012), P(topY + 0.001));
    g.stroke();

    g.restore();
  });

  // Neat tiny U-shaped cheek mark under character's left eye (viewer's right, exact match to zoom_eyes_bangs.png)
  g.strokeStyle = "rgba(38,24,18,0.82)";
  g.lineWidth = P(0.0095);
  g.lineCap = "round";
  g.beginPath();
  g.moveTo(P(0.692), P(0.662));
  g.quadraticCurveTo(P(0.686), P(0.710), P(0.704), P(0.716));
  g.quadraticCurveTo(P(0.722), P(0.710), P(0.716), P(0.662));
  g.stroke();

  // Tiny low unimpressed slightly-curved flat mouth dash (zoom_eyes_bangs.png)
  const mouth: Mouth | undefined = opts.mouth;
  if (!mouth) {
    g.strokeStyle = "rgba(48,28,20,0.84)";
    g.lineWidth = P(0.013);
    g.lineCap = "round";
    g.beginPath();
    g.moveTo(P(0.478), P(0.844));
    g.quadraticCurveTo(P(0.50), P(0.836), P(0.522), P(0.848));
    g.stroke();
  }
}

/**
 * Hero head wrap texture (360° lathe UV, u = 0.5 is front +Z).
 * Uses exact reference face for `tiredFrown` / `heroDefault`, and delegates all other
 * named expressions directly to the engine's `drawFace` / `EXPRESSIONS`.
 */
export function heroHeadTexture(skin: string, expression: string, opts?: FaceOpts): THREE.CanvasTexture {
  const key = "hero_hd_" + skin + "_" + faceKey(expression, opts);
  return makeTex(key, 1024, 512, (g, W, H) => {
    const useHeroDefault = expression === "heroDefault" || expression === "tiredFrown";
    const spec = EXPRESSIONS[expression === "heroDefault" ? "tiredFrown" : expression];
    if (!spec) throw new Error(`unknown expression "${expression}". Known: ${Object.keys(EXPRESSIONS).join(", ")}`);

    // Warm tan skin fill
    g.fillStyle = skin;
    g.fillRect(0, 0, W, H);

    // Painted cylindrical depth shading toward sides/back + top hairline + soft under-chin shadow
    for (let x = 0; x < W; x += 4) {
      const ang = Math.abs((x / W - 0.5) * Math.PI * 2);
      const k = Math.min(1, Math.max(0, (ang - 0.72) / 1.35));
      g.fillStyle = `rgba(92,46,24,${(0.28 * k * k).toFixed(3)})`;
      g.fillRect(x, 0, 4, H);
    }
    const top = g.createLinearGradient(0, 0, 0, 175);
    top.addColorStop(0, "rgba(68,30,18,0.42)");
    top.addColorStop(1, "rgba(68,30,18,0)");
    g.fillStyle = top;
    g.fillRect(0, 0, W, 175);

    const chin = g.createLinearGradient(0, 415, 0, H);
    chin.addColorStop(0, "rgba(68,30,18,0)");
    chin.addColorStop(1, "rgba(68,30,18,0.28)");
    g.fillStyle = chin;
    g.fillRect(0, 415, W, H - 415);

    // Draw face onto square offscreen canvas and project onto front half (-80..80 deg)
    const F = 512;
    const face = document.createElement("canvas");
    face.width = face.height = F;
    const fg = face.getContext("2d")!;

    if (useHeroDefault) {
      if (opts?.mouth) {
        // Draw reference eyes + cheek mark, plus engine's talking mouth shape only
        drawHeroDefaultFace(fg, F, { ...opts, mouth: undefined });
        const mouthCanvas = document.createElement("canvas");
        mouthCanvas.width = mouthCanvas.height = F;
        drawFace(mouthCanvas.getContext("2d")!, F, { eyes: "lines", mouth: opts.mouth }, { mouth: opts.mouth });
        fg.drawImage(mouthCanvas, 0, F * 0.70, F, F * 0.30, 0, F * 0.70, F, F * 0.30);
      } else {
        drawHeroDefaultFace(fg, F, opts);
      }
    } else {
      drawFace(fg, F, spec, opts);
      // Keep the hero's subtle delicate cheek mark across expressions for visual continuity
      fg.strokeStyle = "rgba(42,28,20,0.58)";
      fg.lineWidth = F * 0.008;
      fg.lineCap = "round";
      fg.beginPath();
      fg.moveTo(F * 0.692, F * 0.665);
      fg.quadraticCurveTo(F * 0.687, F * 0.704, F * 0.704, F * 0.708);
      fg.quadraticCurveTo(F * 0.721, F * 0.704, F * 0.714, F * 0.665);
      fg.stroke();
    }

    for (let x = 0; x < W; x++) {
      const ang = (x / W - 0.5) * Math.PI * 2;
      if (Math.abs(ang) > 1.4) continue;
      const sx = (0.5 + Math.sin(ang) / 2) * F;
      g.drawImage(face, sx, 0, 1, F, x, 0, 1, H);
    }
  });
}
