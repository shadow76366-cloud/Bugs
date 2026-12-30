// Long black wrapped item strapped diagonally across the hero's back + chest strap.
// Measured from avatar_front.jpg, avatar_back.jpg, avatar_side_left.jpg, and avatar_side_right.jpg:
// - Upper hooked end behind character's RIGHT shoulder (-X, y ≈ 4.35, z ≈ -0.78).
// - Lower rounded end behind character's LEFT hip/upper thigh (+X, y ≈ 1.48, z ≈ -0.78).
// - Tied bow & trailing strap tail near upper neck on character's right back side.
// - Vertical front strap running over character's right shoulder (-X ≈ -0.58) down the front chest.
import * as THREE from "three";
import { HERO_COLORS } from "./heroDef";

export function buildBackItem(): THREE.Group {
  const grp = new THREE.Group();
  grp.name = "heroBackItem";

  const bagMat = new THREE.MeshStandardMaterial({
    color: HERO_COLORS.bagBlack,
    roughness: 0.72,
    metalness: 0.08,
  });
  const bagDarkMat = new THREE.MeshStandardMaterial({
    color: HERO_COLORS.bagDark,
    roughness: 0.68,
    metalness: 0.12,
  });
  const strapMat = new THREE.MeshStandardMaterial({
    color: HERO_COLORS.strapBlack,
    roughness: 0.65,
    metalness: 0.1,
  });

  // Main long diagonal case/bag group pivoted behind the torso
  const item = new THREE.Group();

  // Slightly tapered tubular body along local Y (-1.6 to +1.38)
  const bodyGeo = new THREE.CylinderGeometry(0.185, 0.215, 2.95, 18, 6);
  const body = new THREE.Mesh(bodyGeo, bagMat);
  body.position.set(0, -0.08, 0);
  body.castShadow = true;
  body.receiveShadow = true;
  item.add(body);

  // Rounded bottom end cap (near hip/thigh)
  const bottomCap = new THREE.Mesh(new THREE.SphereGeometry(0.215, 16, 12), bagMat);
  bottomCap.scale.set(1, 0.9, 1);
  bottomCap.position.set(0, -1.55, 0);
  bottomCap.castShadow = true;
  item.add(bottomCap);

  // Distinctive folded/hooked upper handle-tip bending sharply backward (-Z) as in side views
  const hookCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 1.28, 0),
    new THREE.Vector3(0, 1.56, -0.04),
    new THREE.Vector3(0, 1.62, -0.22),
    new THREE.Vector3(0, 1.44, -0.34),
    new THREE.Vector3(0, 1.12, -0.33),
  ]);
  const hookGeo = new THREE.TubeGeometry(hookCurve, 18, 0.135, 14, false);
  const hook = new THREE.Mesh(hookGeo, bagMat);
  hook.castShadow = true;
  item.add(hook);

  // Flared cloth mouth / gathered cuff at end of the folded flap
  const flare = new THREE.Mesh(new THREE.CylinderGeometry(0.125, 0.195, 0.26, 16), bagDarkMat);
  flare.position.set(0, 1.05, -0.32);
  flare.rotation.x = 0.08;
  flare.castShadow = true;
  item.add(flare);

  // Cinched fabric collar around upper neck of the bag where the bow ties
  const cinch = new THREE.Mesh(new THREE.TorusGeometry(0.20, 0.036, 10, 20), bagDarkMat);
  cinch.rotation.x = Math.PI / 2;
  cinch.position.set(0, 0.88, -0.04);
  cinch.castShadow = true;
  item.add(cinch);

  // Small flared cloth bunching just below cinch band
  const bunch = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.26, 0.34, 16), bagMat);
  bunch.position.set(0.02, 0.72, -0.10);
  bunch.rotation.set(0.24, 0, 0.12);
  bunch.castShadow = true;
  item.add(bunch);

  // Small tied bow knot on back of the cinch
  const knot = new THREE.Mesh(new THREE.SphereGeometry(0.052, 10, 8), strapMat);
  knot.position.set(0, 0.88, -0.24);
  item.add(knot);
  for (const sx of [-1, 1]) {
    const loop = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.068, 0.04), strapMat);
    loop.position.set(sx * 0.10, 0.89, -0.24);
    loop.rotation.set(0.1, -sx * 0.25, sx * 0.32);
    loop.castShadow = true;
    item.add(loop);
  }

  // Position & diagonal angle across the back:
  // Top goes to -X (char right shoulder), bottom goes to +X (char left hip/upper thigh).
  item.position.set(0.06, 2.90, -0.68);
  item.rotation.set(-0.03, 0.03, 0.56); // ~32° diagonal matching avatar_back.jpg
  item.scale.set(0.92, 0.98, 0.92);
  grp.add(item);

  // Long thin hanging black strap tail dropping from the cinch bow down to the right waist edge
  const tailCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-0.42, 3.62, -0.84),
    new THREE.Vector3(-0.54, 3.06, -0.70),
    new THREE.Vector3(-0.68, 2.48, -0.58),
    new THREE.Vector3(-0.80, 2.02, -0.50),
  ]);
  const tailGeo = new THREE.TubeGeometry(tailCurve, 14, 0.038, 6, false);
  tailGeo.scale(1.4, 1, 0.45);
  const tail = new THREE.Mesh(tailGeo, strapMat);
  tail.castShadow = true;
  grp.add(tail);

  // Vertical front shoulder strap over character's RIGHT shoulder (-X ≈ -0.60)
  const frontStrap = new THREE.Mesh(new THREE.BoxGeometry(0.13, 1.98, 0.036), strapMat);
  frontStrap.position.set(-0.60, 3.02, 0.516);
  frontStrap.castShadow = true;
  frontStrap.receiveShadow = true;
  grp.add(frontStrap);

  const topStrap = new THREE.Mesh(new THREE.BoxGeometry(0.135, 0.04, 1.08), strapMat);
  topStrap.position.set(-0.60, 4.012, 0.0);
  topStrap.castShadow = true;
  grp.add(topStrap);

  const backStrap = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.65, 0.04), strapMat);
  backStrap.position.set(-0.60, 3.68, -0.53);
  backStrap.castShadow = true;
  grp.add(backStrap);

  // Lower right hip anchor strap wrapping around bottom of right torso side
  const sideStrap = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.12, 1.04), strapMat);
  sideStrap.position.set(-1.01, 2.12, 0.0);
  grp.add(sideStrap);

  return grp;
}
