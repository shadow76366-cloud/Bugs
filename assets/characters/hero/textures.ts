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

/** Front of the hero's white high-collar asymmetrical anime jacket matching zoom_jacket_hands.png. */
export function heroTorsoFront(): THREE.CanvasTexture {
  return makeTex("hero_tf_v3", 512, 512, (g, S) => {
    // Crisp soft white base
    g.fillStyle = "#f2f4f8";
    g.fillRect(0, 0, S, S);

    // Subtle top-down cool volume gradient
    const bg = g.createLinearGradient(0, 0, 0, S);
    bg.addColorStop(0, "rgba(255,255,255,0.28)");
    bg.addColorStop(0.55, "rgba(186,204,222,0.06)");
    bg.addColorStop(1, "rgba(154,178,200,0.26)");
    g.fillStyle = bg;
    g.fillRect(0, 0, S, S);

    // Left edge (viewer left / char right) sweeping cool blue-grey drape shadow
    fillFold(
      g,
      S,
      [
        [0.0, 0.42],
        [0.09, 0.48],
        [0.14, 0.72],
        [0.06, 0.90],
        [0.0, 0.92],
      ],
      "#c5d5e4",
      "#5f7285",
      0.004,
    );

    // Right side (viewer right / char left) large signature blue-grey cel shadow block
    fillFold(
      g,
      S,
      [
        [0.64, 0.92],
        [0.72, 0.80],
        [0.79, 0.65],
        [0.84, 0.48],
        [0.92, 0.24],
        [1.0, 0.30],
        [1.0, 0.95],
      ],
      "#c2d4e4",
      "",
      0,
    );

    // Diagonal mid-right wing crease protruding leftward from side shadow
    fillFold(
      g,
      S,
      [
        [0.52, 0.73],
        [0.78, 0.66],
        [0.85, 0.76],
        [0.66, 0.79],
      ],
      "#b9cddf",
      "#566779",
      0.005,
    );

    // Center-chest V-chevron fold shadow (exact placement from zoom_jacket_hands.png)
    fillFold(
      g,
      S,
      [
        [0.24, 0.43],
        [0.44, 0.54],
        [0.63, 0.48],
        [0.43, 0.62],
      ],
      "#b9cde0",
      "#5b6d80",
      0.005,
    );

    // Diagonal sweeping lower torso shadow creases toward side-closing seam
    fillFold(
      g,
      S,
      [
        [0.23, 0.74],
        [0.50, 0.84],
        [0.72, 0.82],
        [0.52, 0.90],
        [0.20, 0.83],
      ],
      "#b4c8dc",
      "#5a6c7e",
      0.004,
    );

    // Lower soft white gathered hem band with light blue underside & black belt loops
    g.fillStyle = "#b8cbe0";
    g.fillRect(0, S * 0.895, S, S * 0.055);
    g.fillStyle = "#e5ecf4";
    g.fillRect(0, S * 0.895, S, S * 0.022);

    // Double-stitched asymmetrical side-closing overlap seam (collar -> gold button -> hem)
    g.strokeStyle = "#627180";
    g.lineWidth = S * 0.007;
    g.lineJoin = "round";
    g.beginPath();
    g.moveTo(S * 0.50, S * 0.0);
    g.lineTo(S * 0.75, S * 0.14);
    g.lineTo(S * 0.73, S * 0.95);
    g.stroke();

    g.strokeStyle = "#96a5b5";
    g.lineWidth = S * 0.0045;
    g.beginPath();
    g.moveTo(S * 0.525, S * 0.0);
    g.lineTo(S * 0.775, S * 0.145);
    g.lineTo(S * 0.755, S * 0.95);
    g.stroke();

    // Subtle upper lapel fold crease running under the gold chest button
    fillFold(
      g,
      S,
      [
        [0.64, 0.19],
        [0.74, 0.16],
        [0.69, 0.24],
      ],
      "#aebfd1",
      "",
      0,
    );

    // Crisp anime accent crease strokes
    g.strokeStyle = "#4d5d6d";
    g.lineWidth = S * 0.0065;
    g.lineCap = "round";
    g.beginPath();
    g.moveTo(S * 0.16, S * 0.34);
    g.lineTo(S * 0.35, S * 0.48);
    g.moveTo(S * 0.23, S * 0.65);
    g.lineTo(S * 0.38, S * 0.73);
    g.moveTo(S * 0.34, S * 0.72);
    g.lineTo(S * 0.72, S * 0.84);
    g.stroke();

    // Lower hem seam line
    g.strokeStyle = "#5c6d7e";
    g.lineWidth = S * 0.0065;
    g.beginPath();
    g.moveTo(0, S * 0.90);
    g.lineTo(S, S * 0.90);
    g.moveTo(0, S * 0.945);
    g.lineTo(S, S * 0.945);
    g.stroke();

    // Crisp white waistband strip with dark belt loops peeking at very bottom (exact match to zoom_jacket_hands.png)
    g.fillStyle = "#e8eef5";
    g.fillRect(0, S * 0.95, S, S * 0.05);
    g.fillStyle = "#171a22";
    for (const lx of [0.06, 0.22, 0.42, 0.62, 0.80]) {
      g.fillRect(S * lx, S * 0.955, S * 0.042, S * 0.045);
    }

    // Soft collar neck shadow
    const neckSh = g.createRadialGradient(S * 0.5, S * 0.0, S * 0.04, S * 0.5, S * 0.02, S * 0.30);
    neckSh.addColorStop(0, "rgba(102,122,144,0.30)");
    neckSh.addColorStop(1, "rgba(102,122,144,0)");
    g.fillStyle = neckSh;
    g.fillRect(0, 0, S, S * 0.22);

    // Subtle painted button fallback under the raised 3D button
    const bx = S * 0.742;
    const by = S * 0.165;
    g.fillStyle = HERO_COLORS.buttonGoldDark;
    g.beginPath();
    g.arc(bx, by, S * 0.026, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = HERO_COLORS.buttonGold;
    g.beginPath();
    g.arc(bx - S * 0.004, by - S * 0.004, S * 0.019, 0, Math.PI * 2);
    g.fill();
  });
}

/** Back of the hero's white jacket (2x2 studs). */
export function heroTorsoBack(): THREE.CanvasTexture {
  return makeTex("hero_tb_v3", 512, 512, (g, S) => {
    g.fillStyle = "#f2f4f8";
    g.fillRect(0, 0, S, S);

    const bg = g.createLinearGradient(0, 0, 0, S);
    bg.addColorStop(0, "rgba(255,255,255,0.22)");
    bg.addColorStop(0.65, "rgba(185,201,217,0.08)");
    bg.addColorStop(1, "rgba(155,176,198,0.28)");
    g.fillStyle = bg;
    g.fillRect(0, 0, S, S);

    fillFold(
      g,
      S,
      [
        [0.0, 0.28],
        [0.18, 0.36],
        [0.20, 0.68],
        [0.08, 0.85],
        [0.0, 0.90],
      ],
      "#c4d4e4",
      "",
      0,
    );
    fillFold(
      g,
      S,
      [
        [1.0, 0.35],
        [0.80, 0.44],
        [0.84, 0.72],
        [1.0, 0.88],
      ],
      "#c4d4e4",
      "",
      0,
    );
    fillFold(
      g,
      S,
      [
        [0.34, 0.58],
        [0.54, 0.48],
        [0.48, 0.66],
        [0.64, 0.62],
        [0.46, 0.76],
        [0.28, 0.72],
      ],
      "#bad0e2",
      "#607386",
      0.005,
    );

    g.strokeStyle = "#566778";
    g.lineWidth = S * 0.006;
    g.lineCap = "round";
    g.beginPath();
    g.moveTo(S * 0.28, S * 0.22);
    g.lineTo(S * 0.42, S * 0.14);
    g.moveTo(S * 0.26, S * 0.78);
    g.lineTo(S * 0.46, S * 0.86);
    g.moveTo(S * 0.64, S * 0.35);
    g.lineTo(S * 0.78, S * 0.46);
    g.stroke();

    g.fillStyle = "#b8cbe0";
    g.fillRect(0, S * 0.90, S, S * 0.10);
    g.strokeStyle = "#5c6d7e";
    g.lineWidth = S * 0.007;
    g.beginPath();
    g.moveTo(0, S * 0.905);
    g.lineTo(S, S * 0.905);
    g.stroke();
  });
}

/** Torso side texture. */
export function heroTorsoSide(): THREE.CanvasTexture {
  return makeTex("hero_ts_v3", 256, 256, (g, S) => {
    g.fillStyle = "#f2f4f8";
    g.fillRect(0, 0, S, S);
    const bg = g.createLinearGradient(0, 0, 0, S);
    bg.addColorStop(0, "rgba(255,255,255,0.20)");
    bg.addColorStop(0.70, "rgba(185,201,217,0.14)");
    bg.addColorStop(1, "rgba(155,176,198,0.34)");
    g.fillStyle = bg;
    g.fillRect(0, 0, S, S);
    g.fillStyle = "#b8cbe0";
    g.fillRect(0, S * 0.9, S, S * 0.1);
    g.strokeStyle = "#5c6d7e";
    g.lineWidth = 2;
    g.beginPath();
    g.moveTo(0, S * 0.905);
    g.lineTo(S, S * 0.905);
    g.stroke();
  });
}

/** Sleeve texture matching zoom_jacket_hands.png: chunky white sleeve, angular blue-grey elbow folds, warm tan shaded hand. */
export function heroArmSide(face: "front" | "side" | "back", flipX = false): THREE.CanvasTexture {
  return makeTex(`hero_arm_v4_${face}_${flipX ? "m" : "n"}`, 256, 512, (g, W, H) => {
    if (flipX) {
      g.translate(W, 0);
      g.scale(-1, 1);
    }
    // Warm tan skin at bottom (hands & subtle lower wrist)
    g.fillStyle = "#d99d72";
    g.fillRect(0, 0, W, H);

    // Hand shading + faint angled anime wrist/knuckle accent lines (zoom_jacket_hands.png)
    const sg = g.createLinearGradient(0, H * 0.85, 0, H);
    sg.addColorStop(0, "rgba(128,70,40,0.42)");
    sg.addColorStop(0.35, "rgba(128,70,40,0.04)");
    sg.addColorStop(0.85, "rgba(255,220,192,0.14)");
    sg.addColorStop(1, "rgba(118,62,36,0.26)");
    g.fillStyle = sg;
    g.fillRect(0, H * 0.85, W, H * 0.15);

    g.strokeStyle = "rgba(104,54,32,0.62)";
    g.lineWidth = 3.2;
    g.lineCap = "round";
    g.beginPath();
    g.moveTo(W * 0.24, H * 0.88);
    g.lineTo(W * 0.34, H * 0.96);
    g.moveTo(W * 0.68, H * 0.90);
    g.lineTo(W * 0.80, H * 0.95);
    g.moveTo(W * 0.14, H * 0.94);
    g.lineTo(W * 0.26, H * 0.91);
    g.stroke();

    // Sleeve covers upper 86%
    const cuffY = H * 0.86;
    g.fillStyle = "#f2f4f8";
    g.fillRect(0, 0, W, cuffY);

    const soft = g.createLinearGradient(0, 0, 0, cuffY);
    soft.addColorStop(0, "rgba(255,255,255,0.20)");
    soft.addColorStop(0.65, "rgba(186,204,222,0.08)");
    soft.addColorStop(1, "rgba(155,178,200,0.26)");
    g.fillStyle = soft;
    g.fillRect(0, 0, W, cuffY);

    if (face === "front" || face === "back") {
      // Bold sweeping angular blue-grey elbow folds matching zoom_jacket_hands.png!
      g.fillStyle = "#bdd0e2";
      g.beginPath();
      g.moveTo(0, H * 0.28);
      g.lineTo(W * 0.36, H * 0.48);
      g.lineTo(W * 0.72, H * 0.46);
      g.lineTo(W * 0.44, H * 0.60);
      g.lineTo(W * 0.76, H * 0.66);
      g.lineTo(W * 0.48, H * 0.79);
      g.lineTo(0, H * 0.83);
      g.closePath();
      g.fill();

      // Inner bright crisp notch highlight inside elbow fold
      g.fillStyle = "#f2f4f8";
      g.beginPath();
      g.moveTo(W * 0.14, H * 0.56);
      g.lineTo(W * 0.36, H * 0.52);
      g.lineTo(W * 0.26, H * 0.64);
      g.closePath();
      g.fill();

      // Crisp dark slate anime crease lines
      g.strokeStyle = "#48596a";
      g.lineWidth = 3.8;
      g.lineCap = "round";
      g.lineJoin = "round";
      g.beginPath();
      g.moveTo(W * 0.08, H * 0.38);
      g.quadraticCurveTo(W * 0.28, H * 0.42, W * 0.48, H * 0.47);
      g.moveTo(W * 0.12, H * 0.52);
      g.quadraticCurveTo(W * 0.42, H * 0.55, W * 0.70, H * 0.46);
      g.moveTo(W * 0.10, H * 0.64);
      g.quadraticCurveTo(W * 0.38, H * 0.62, W * 0.66, H * 0.70);
      g.moveTo(W * 0.14, H * 0.74);
      g.quadraticCurveTo(W * 0.38, H * 0.74, W * 0.62, H * 0.78);
      g.stroke();
    } else {
      const sh = g.createLinearGradient(0, H * 0.48, 0, cuffY);
      sh.addColorStop(0, "rgba(186,204,220,0)");
      sh.addColorStop(1, "rgba(162,186,208,0.34)");
      g.fillStyle = sh;
      g.fillRect(0, H * 0.48, W, cuffY - H * 0.48);
    }

    // Crisp sleeve cuff rim
    g.fillStyle = "#d9e3ee";
    g.fillRect(0, cuffY - H * 0.044, W, H * 0.044);
    g.strokeStyle = "#5c6d7e";
    g.lineWidth = 3.8;
    g.beginPath();
    g.moveTo(0, cuffY - H * 0.044);
    g.lineTo(W, cuffY - H * 0.044);
    g.moveTo(0, cuffY - 1.5);
    g.lineTo(W, cuffY - 1.5);
    g.stroke();
  });
}

/** Baggy black pants + crisp white sneaker base texture for one leg (1x2 studs). */
export function heroLegSide(face: "front" | "back" | "outer" | "inner", side: "L" | "R"): THREE.CanvasTexture {
  return makeTex(`hero_leg_${face}_${side}`, 256, 512, (g, W, H) => {
    const shoeY = H * 0.885;
    // Deep blue-black baggy pants
    g.fillStyle = HERO_COLORS.pantsBlack;
    g.fillRect(0, 0, W, shoeY);

    // Subtle fabric gradient
    const pg = g.createLinearGradient(0, 0, 0, shoeY);
    pg.addColorStop(0, "rgba(42,48,64,0.30)");
    pg.addColorStop(0.55, "rgba(18,20,28,0.0)");
    pg.addColorStop(1, "rgba(8,10,14,0.45)");
    g.fillStyle = pg;
    g.fillRect(0, 0, W, shoeY);

    // Bold dark anime fold creases (matching avatar_front.jpg)
    g.fillStyle = HERO_COLORS.pantsFold;
    g.strokeStyle = "#080a0e";
    g.lineWidth = 6;
    g.lineCap = "round";
    g.lineJoin = "round";

    if (face === "front") {
      const inner = side === "L" ? 0 : W;
      const outer = side === "L" ? W : 0;
      const dir = side === "L" ? 1 : -1;
      // Diagonal upper-thigh crease
      g.beginPath();
      g.moveTo(inner + dir * W * 0.06, H * 0.24);
      g.quadraticCurveTo(W * 0.5, H * 0.34, outer - dir * W * 0.14, H * 0.20);
      g.lineTo(outer - dir * W * 0.22, H * 0.30);
      g.quadraticCurveTo(W * 0.5, H * 0.42, inner + dir * W * 0.06, H * 0.30);
      g.closePath();
      g.fill();

      // Knee baggy fold V
      g.beginPath();
      g.moveTo(W * 0.12, H * 0.54);
      g.quadraticCurveTo(W * 0.5, H * 0.62, W * 0.88, H * 0.52);
      g.stroke();
      g.beginPath();
      g.moveTo(W * 0.22, H * 0.60);
      g.quadraticCurveTo(W * 0.48, H * 0.68, W * 0.82, H * 0.58);
      g.lineTo(W * 0.66, H * 0.72);
      g.quadraticCurveTo(W * 0.45, H * 0.68, W * 0.26, H * 0.74);
      g.closePath();
      g.fill();

      // Soft radial highlight on front thigh/shin so baggy shape reads smoothly without a hard oval
      const th = g.createRadialGradient(W * 0.48, H * 0.42, 0, W * 0.48, H * 0.42, W * 0.42);
      th.addColorStop(0, "rgba(105,118,148,0.22)");
      th.addColorStop(1, "rgba(105,118,148,0)");
      g.fillStyle = th;
      g.fillRect(0, H * 0.24, W, H * 0.36);

      // Subtle white belt loop strip near top inner edge
      g.fillStyle = HERO_COLORS.sashWhite;
      g.fillRect(side === "L" ? 0 : W * 0.82, 0, W * 0.18, H * 0.035);
    } else if (face === "back") {
      g.beginPath();
      g.moveTo(W * 0.14, H * 0.48);
      g.quadraticCurveTo(W * 0.5, H * 0.55, W * 0.86, H * 0.48);
      g.stroke();
      g.beginPath();
      g.moveTo(W * 0.18, H * 0.68);
      g.quadraticCurveTo(W * 0.52, H * 0.74, W * 0.82, H * 0.64);
      g.stroke();
    } else {
      g.beginPath();
      g.moveTo(W * 0.15, H * 0.56);
      g.quadraticCurveTo(W * 0.5, H * 0.63, W * 0.85, H * 0.54);
      g.stroke();
      g.beginPath();
      g.moveTo(W * 0.2, H * 0.74);
      g.quadraticCurveTo(W * 0.5, H * 0.80, W * 0.85, H * 0.72);
      g.stroke();
    }

    // Crisp white chunky sneaker band at bottom of leg
    g.fillStyle = HERO_COLORS.shoeWhite;
    g.fillRect(0, shoeY, W, H - shoeY);

    // Subtle grey sole rim and seam details
    g.fillStyle = "#c9ced8";
    g.fillRect(0, H * 0.96, W, H * 0.04);
    g.strokeStyle = "#8a91a0";
    g.lineWidth = 3;
    g.beginPath();
    g.moveTo(0, shoeY + 2);
    g.lineTo(W, shoeY + 2);
    g.moveTo(0, H * 0.96);
    g.lineTo(W, H * 0.96);
    if (face === "front") {
      g.moveTo(W * 0.25, shoeY + 8);
      g.lineTo(W * 0.75, shoeY + 8);
    } else if (face === "outer" || face === "inner") {
      g.moveTo(W * 0.18, H * 0.935);
      g.lineTo(W * 0.82, H * 0.935);
    }
    g.stroke();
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
