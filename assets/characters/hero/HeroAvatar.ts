// HeroAvatar: full procedural Three.js implementation of the user's character.
// Uses the engine's EXACT skeleton hierarchy, bone pivots, headGeometry(), Pose format,
// and expression system (src/engine/avatar & src/engine/anim/clips.ts). No GLB files.
import * as THREE from "three";
import type { CharacterDef } from "../../../src/schema/cast";
import type { Pose } from "../../../src/engine/anim/clips";
import { headGeometry } from "../../../src/engine/avatar/build";
import { faceKey, type FaceOpts } from "../../../src/engine/avatar/faces";
import { buildBackItem } from "./backItem";
import { buildHeroHair } from "./hair";
import { buildHeroHat } from "./hat";
import { HERO_COLORS, HERO_DEF } from "./heroDef";
import { buildArmDetails, buildLegDetails, buildTorsoDetails, makeBaggyLegGeo, makeRoundedSleeveGeo } from "./outfitMeshes";
import {
  heroArmSide,
  heroHeadTexture,
  heroLegSide,
  heroTorsoBack,
  heroTorsoFront,
  heroTorsoSide,
} from "./textures";

const TORSO = new THREE.BoxGeometry(1.94, 1.98, 1.04);
const d2r = Math.PI / 180;

const mat = (o: THREE.MeshStandardMaterialParameters) =>
  new THREE.MeshStandardMaterial({ roughness: 0.84, metalness: 0, ...o });

export class HeroAvatar {
  readonly root = new THREE.Group(); // place and yaw this (feet at y = 0, facing +Z)
  readonly def: CharacterDef = HERO_DEF;

  private lean = new THREE.Group(); // torsoPitch + rootY
  private head = new THREE.Group();
  private shoulder: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private hip: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private headMat: THREE.MeshStandardMaterial;
  private expression = "";

  constructor(expression = "tiredFrown") {
    this.root.name = "heroAvatar";
    this.root.add(this.lean);

    const shadow = <T extends THREE.Mesh>(m: T): T => {
      m.castShadow = true;
      m.receiveShadow = true;
      return m;
    };

    // === Torso (2x2x1 at y = 2..4) ===
    const tSide = mat({ map: heroTorsoSide() });
    const tTop = mat({ color: HERO_COLORS.jacketWhite });
    const tFront = mat({ map: heroTorsoFront() });
    const tBack = mat({ map: heroTorsoBack() });
    const torso = shadow(new THREE.Mesh(TORSO, [tSide, tSide, tTop, tTop, tFront, tBack]));
    torso.position.y = 2.99;
    this.lean.add(torso);

    // 3D jacket details (collar, gold buttons, shoulder bevel, loose hem, belt loops, white drawstrings)
    this.lean.add(buildTorsoDetails());

    // Long black item strapped diagonally across the back + front shoulder strap
    this.lean.add(buildBackItem());

    // === Arms & Legs (using exact engine shoulder/hip pivot coordinates & rotation orders) ===
    const armOuter = mat({ map: heroArmSide("side") });
    const armTop = mat({ color: HERO_COLORS.jacketWhite });
    const handMat = mat({ color: "#d99f74" });
    const sleeveGeo = makeRoundedSleeveGeo(1.08, 1.66, 1.06);

    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      const armFront = mat({ map: heroArmSide("front", s === "R") });
      const armBack = mat({ map: heroArmSide("back", s === "L") });

      // Arm shoulder pivot at top corner of torso (±1, 4, 0)
      this.shoulder[s].position.set(sx * 1, 4, 0);
      this.shoulder[s].rotation.order = "ZXY";
      const armGrp = new THREE.Group();
      // Subtle natural relaxed outward angle baked onto child mesh so poses stay clean
      armGrp.rotation.z = sx * 0.025;
      const arm = shadow(new THREE.Mesh(sleeveGeo, [armOuter, armOuter, armTop, handMat, armFront, armBack]));
      arm.position.set(sx * 0.58, -0.88, 0);
      armGrp.add(arm);
      armGrp.add(buildArmDetails(sx));
      this.shoulder[s].add(armGrp);
      this.lean.add(this.shoulder[s]);

      // Leg hip pivot at (±0.5, 2, 0)
      this.hip[s].position.set(sx * 0.5, 2, 0);
      const lFront = mat({ map: heroLegSide("front", s), roughness: 0.88 });
      const lBack = mat({ map: heroLegSide("back", s), roughness: 0.88 });
      const lOuter = mat({ map: heroLegSide("outer", s), roughness: 0.88 });
      const lInner = mat({ map: heroLegSide("inner", s), roughness: 0.88 });
      const lTop = mat({ color: HERO_COLORS.pantsBlack, roughness: 0.88 });
      const sole = mat({ color: HERO_COLORS.shoeWhite, roughness: 0.72 });
      const legMats =
        s === "L"
          ? [lOuter, lInner, lTop, sole, lFront, lBack]
          : [lInner, lOuter, lTop, sole, lFront, lBack];
      // Sculpted single-piece flared baggy pants (no overlapping rectangular BoxGeometry!)
      const leg = shadow(new THREE.Mesh(makeBaggyLegGeo(sx), legMats));
      leg.position.set(sx * 0.02, -0.89, 0.01);
      this.hip[s].add(leg);
      this.hip[s].add(buildLegDetails(sx));
      this.lean.add(this.hip[s]);
    }

    // === Head (engine's rounded cylinder widened to match reference proportions) ===
    this.head.position.set(0, 3.96, 0);
    this.headMat = mat({ roughness: 0.72 });
    const headMesh = shadow(new THREE.Mesh(headGeometry(), this.headMat));
    headMesh.scale.set(1.11, 0.96, 1.06);
    this.head.add(headMesh);

    // Messy dense white hair with dark red streaks
    this.head.add(buildHeroHair());

    // Iconic thick wide-brim white hat with red band, curved mask, large bow, medallion, bead chains & leaf feathers
    this.head.add(buildHeroHat());

    this.lean.add(this.head);
    this.setExpression(expression);
  }

  /** Hide everything but the head (matches Avatar API used by expression sheets). */
  showOnlyHead() {
    for (const c of this.lean.children) c.visible = c === this.head;
  }

  /** Swap the face decal using the engine's expression keys and FaceOpts. */
  setExpression(name: string, opts?: FaceOpts) {
    const key = faceKey(name, opts);
    if (key === this.expression) return;
    this.expression = key;
    this.headMat.map = heroHeadTexture(this.def.skin, name, opts);
    this.headMat.needsUpdate = true;
  }

  /** Apply an engine Pose (degrees). Matches Avatar.setPose() identically. */
  setPose(p: Pose) {
    const v = (k: string) => p[k] ?? 0;
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      const pitch = v(`${s}.shoulderPitch`);
      const roll = v(`${s}.shoulderRoll`);
      this.shoulder[s].rotation.set(-pitch * d2r, 0, sx * roll * d2r * (Math.cos(pitch * d2r) >= 0 ? 1 : -1));
      this.hip[s].rotation.set(-v(`${s}.hipPitch`) * d2r, 0, 0);
    }
    this.head.rotation.set(v("headPitch") * d2r, v("headYaw") * d2r, v("headRoll") * d2r, "YXZ");
    this.lean.rotation.x = v("torsoPitch") * d2r;
    this.lean.position.y = v("rootY");
  }

  /** Attachment point at the end of an arm (for held props and hand VFX). */
  handAnchor(s: "L" | "R") {
    const a = new THREE.Object3D();
    a.position.set((s === "L" ? 1 : -1) * 0.5, -2, 0);
    this.shoulder[s].add(a);
    return a;
  }
}

export const buildHero = (expression = "tiredFrown") => new HeroAvatar(expression);
