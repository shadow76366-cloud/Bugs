// Converted story-kit models (assets/kit/models/*.json): positions in studs, vertex colours, triangle indices.
import * as THREE from "three";
import parkBench from "../../../assets/kit/models/parkBench.json";
import streetLamp from "../../../assets/kit/models/streetLamp.json";
import wallClock from "../../../assets/kit/models/wallClock.json";
import bookshelf from "../../../assets/kit/models/bookshelf.json";

type Model = { name: string; size: number[]; v: number[]; c: number[]; f: number[] };
const DATA: Record<string, Model> = { parkBench, streetLamp, wallClock, bookshelf } as unknown as Record<string, Model>;
const cache = new Map<string, THREE.BufferGeometry>();

const geometryOf = (key: string) => {
  let g = cache.get(key);
  if (!g) {
    const d = DATA[key];
    g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(d.v, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(d.c, 3));
    g.setIndex(d.f);
    g.computeVertexNormals();
    cache.set(key, g);
  }
  return g;
};

/** one converted model as a mesh. tint multiplies the vertex colours; emissive adds self-light. */
export const kitModel = (key: "parkBench" | "streetLamp" | "wallClock" | "bookshelf",
  opts: { tint?: string; emissive?: string; emissiveIntensity?: number; roughness?: number } = {}) => {
  const mat = new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: opts.roughness ?? 0.8, metalness: 0,
    color: new THREE.Color(opts.tint ?? "#ffffff"),
    emissive: new THREE.Color(opts.emissive ?? "#000000"), emissiveIntensity: opts.emissiveIntensity ?? 0,
  });
  const m = new THREE.Mesh(geometryOf(key), mat);
  m.castShadow = true; m.receiveShadow = true;
  return m;
};
export const kitModelSize = (key: keyof typeof DATA) => DATA[key].size;
