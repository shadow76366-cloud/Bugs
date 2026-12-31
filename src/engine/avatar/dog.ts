// The blocky town dog: a low-poly, box-built pet drawn in the same style as the studio avatars.
// Same API as Avatar (root, setPose, setExpression) so the reel program can drive it with the shared clips.
// Units are studs. Feet at y = 0, facing +Z.
import * as THREE from "three";
import type { DogDef } from "../../schema/cast";
import type { Pose } from "../anim/clips";
import type { FaceOpts } from "./faces";

const d2r = Math.PI / 180;
const mat = (color: string, o: THREE.MeshStandardMaterialParameters = {}) =>
  new THREE.MeshStandardMaterial({ color, roughness: 0.85, metalness: 0, ...o });

export class DogAvatar {
  readonly root = new THREE.Group();
  private lean = new THREE.Group();
  private head = new THREE.Group();
  private jaw = new THREE.Group();
  private tail = new THREE.Group();
  private leg: Record<string, THREE.Group> = {};
  private brows: [THREE.Mesh, THREE.Mesh];
  private eyes: THREE.Group[] = [];
  private pupils: THREE.Mesh[] = [];
  private tongue: THREE.Mesh;

  constructor(readonly def: DogDef, expression = "neutralTalk") {
    const coat = def.color ?? "#c98a4a", dark = def.accent ?? "#7a4a24";
    const cream = "#f2dfc2", pink = "#e8788a", ink = "#16110e";
    const shadow = (m: THREE.Mesh) => { m.castShadow = true; m.receiveShadow = true; return m; };
    const box = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d);
    this.root.add(this.lean);

    // body and chest
    const body = shadow(new THREE.Mesh(box(1.5, 1.15, 2.5), mat(coat)));
    body.position.y = 1.32;
    const belly = shadow(new THREE.Mesh(box(1.2, 0.5, 1.2), mat(cream)));
    belly.position.set(0, 0.98, 0.55);
    const collar = shadow(new THREE.Mesh(box(1.18, 0.24, 1.02), mat("#d42a2a", { roughness: 0.6 })));
    collar.position.set(0, 1.88, 1.08);
    this.lean.add(body, belly, collar);

    // legs (four pivots at the shoulders / hips)
    for (const [key, x, z, front] of [["FL", -0.52, 0.9, 1], ["FR", 0.52, 0.9, 1], ["BL", -0.52, -0.9, 0], ["BR", 0.52, -0.9, 0]] as const) {
      const g = new THREE.Group();
      g.position.set(x, 1.0, z);
      const leg = shadow(new THREE.Mesh(box(0.42, 1.0, 0.42), mat(coat)));
      leg.position.y = -0.5;
      const paw = shadow(new THREE.Mesh(box(0.46, 0.22, 0.58), mat(front ? cream : dark)));
      paw.position.set(0, -0.92, 0.08);
      g.add(leg, paw);
      this.leg[key] = g;
      this.lean.add(g);
    }

    // tail
    this.tail.position.set(0, 1.72, -1.22);
    const tailMesh = shadow(new THREE.Mesh(box(0.24, 1.0, 0.24), mat(dark)));
    tailMesh.position.y = 0.45;
    const tailTip = shadow(new THREE.Mesh(box(0.3, 0.28, 0.3), mat(cream)));
    tailTip.position.y = 0.92;
    this.tail.add(tailMesh, tailTip);
    this.tail.rotation.x = -0.55;
    this.lean.add(this.tail);

    // head
    this.head.position.set(0, 2.05, 1.28);
    const skull = shadow(new THREE.Mesh(box(1.32, 1.12, 1.16), mat(coat)));
    skull.position.y = 0.42;
    const snout = shadow(new THREE.Mesh(box(0.62, 0.4, 0.56), mat(cream)));
    snout.position.set(0, 0.3, 0.82);
    const nose = shadow(new THREE.Mesh(box(0.24, 0.18, 0.16), mat(ink, { roughness: 0.4 })));
    nose.position.set(0, 0.42, 1.1);
    this.head.add(skull, snout, nose);
    for (const sx of [-1, 1]) {
      const ear = shadow(new THREE.Mesh(box(0.3, 0.7, 0.48), mat(dark)));
      ear.position.set(sx * 0.62, 0.92, 0.02);
      ear.rotation.z = sx * 0.32;
      this.head.add(ear);
      const eye = new THREE.Group();
      eye.position.set(sx * 0.33, 0.64, 0.59);
      const white = new THREE.Mesh(new THREE.SphereGeometry(0.17, 12, 10), mat("#ffffff", { roughness: 0.5 }));
      white.scale.set(0.9, 1.05, 0.45);
      const pupil = new THREE.Mesh(new THREE.SphereGeometry(0.085, 10, 8), mat(ink, { roughness: 0.4 }));
      pupil.position.set(0, 0, 0.075);
      eye.add(white, pupil);
      this.eyes.push(eye);
      this.pupils.push(pupil);
      this.head.add(eye);
    }
    const browGeo = box(0.36, 0.09, 0.09);
    this.brows = [0, 1].map((i) => {
      const b = shadow(new THREE.Mesh(browGeo, mat(dark)));
      b.position.set((i === 0 ? -1 : 1) * 0.33, 0.9, 0.63);
      this.head.add(b);
      return b;
    }) as [THREE.Mesh, THREE.Mesh];

    // jaw and tongue: the jaw swings open for a bark or a talking mouth
    this.jaw.position.set(0, 0.12, 0.58);
    const jawMesh = shadow(new THREE.Mesh(box(0.56, 0.16, 0.5), mat(cream)));
    jawMesh.position.set(0, -0.06, 0.24);
    this.tongue = new THREE.Mesh(box(0.26, 0.07, 0.34), mat(pink, { roughness: 0.6 }));
    this.tongue.position.set(0, 0.02, 0.3);
    this.tongue.visible = false;
    this.jaw.add(jawMesh, this.tongue);
    this.head.add(this.jaw);
    this.lean.add(this.head);

    this.setExpression(expression);
  }

  showOnlyHead() {
    for (const c of this.lean.children) c.visible = c === this.head;
    this.lean.position.y = -1.65;
  }

  /** swap the expression: brows, eyes and mouth are posed by name (unknown names fall back to neutral) */
  setExpression(name: string, opts?: FaceOpts) {
    const angry = ["angryTalk", "angryFrown", "grittedAngry", "scream"].includes(name);
    const worried = ["worried", "nervous"].includes(name);
    const happy = ["happyArcs", "bigHappy", "laugh", "dotSmile", "smug"].includes(name);
    const shock = ["hollowShock", "blank", "deadpan"].includes(name);
    for (const [i, b] of this.brows.entries()) {
      const sx = i === 0 ? -1 : 1;
      b.rotation.z = (angry ? sx * -0.42 : worried ? sx * 0.34 : happy ? sx * -0.12 : 0);
      b.position.y = angry ? 0.82 : 0.9;
    }
    const blink = opts?.blink === true;
    const talk = opts?.mouth !== undefined;
    for (const [i, eye] of this.eyes.entries()) {
      const sx = i === 0 ? -1 : 1;
      eye.scale.set(1, blink ? 0.12 : shock ? 1.22 : 1, 1);
      const [lx, ly] = opts?.look ?? (worried ? [0.03, 0] : [0, 0]);
      this.pupils[i].position.x = lx * 1.6 + (happy ? sx * 0.01 : 0);
      this.pupils[i].position.y = -ly * 1.6;
    }
    // mouth: open when it barks or talks, otherwise a small tongue-less closed mouth (the jaw stays shut)
    const open = talk || name === "scream" || name === "laugh";
    this.jaw.rotation.x = open ? 0.5 : angry ? 0.12 : 0;
    this.tongue.visible = open || happy;
    if (open) this.jaw.rotation.x = talk ? 0.38 : 0.55;
  }

  /** apply a pose. Shared human channels + dog channels: jaw (deg), tail (deg), barkHop is rootY. */
  setPose(p: Pose) {
    const v = (k: string) => p[k] ?? 0;
    this.lean.position.y = v("rootY");
    this.lean.rotation.x = v("torsoPitch") * d2r;
    this.head.rotation.set(v("headPitch") * d2r, v("headYaw") * d2r, v("headRoll") * d2r, "YXZ");
    this.jaw.rotation.x += v("jaw") * d2r;
    this.tail.rotation.set(-0.55 + v("tailLift") * d2r, v("tail") * d2r, 0);
    const fl = v("L.hipPitch"), fr = v("R.hipPitch");
    this.leg.FL.rotation.x = -fl * d2r;
    this.leg.FR.rotation.x = -fr * d2r;
    this.leg.BL.rotation.x = fr * 0.8 * d2r;
    this.leg.BR.rotation.x = fl * 0.8 * d2r;
  }

  /** attachment point in front of the mouth (kept for API parity with Avatar) */
  handAnchor(_s: "L" | "R") {
    const a = new THREE.Object3D();
    a.position.set(0, 0.1, 1.25);
    this.head.add(a);
    return a;
  }
}
