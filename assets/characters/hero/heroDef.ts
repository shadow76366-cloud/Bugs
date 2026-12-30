// Canonical palette & engine CharacterDef for the hero character.
// Do NOT alter colors or proportions without explicit user approval.
import type { CharacterDef } from "../../../src/schema/cast";

export const HERO_COLORS = {
  // Skin & face
  skin: "#d29666",
  skinShadow: "#9d623b",
  ink: "#0b0b0b",

  // Hat
  hatWhite: "#f2f4f8",
  hatShade: "#c8ced8",
  hatBrimUnder: "#dde2ea",
  bandRed: "#4d0b15",
  bandRedBright: "#721423",
  bandRedDark: "#2b050b",
  maskTrim: "#f5f5f7",
  pearl: "#f0edf2",
  medallionMetal: "#858994",
  medallionRim: "#3e0a13",
  bead: "#3b0710",
  feather: "#4a0c16",
  featherTip: "#2e060d",

  // Hair
  hairWhite: "#f2f2f6",
  hairMid: "#dcdce4",
  hairRed: "#63101d",
  hairRedDark: "#38070f",

  // Outfit
  jacketWhite: "#f0f3f7",
  jacketShade: "#b9c9d9",
  jacketSeam: "#5d6a78",
  buttonGold: "#c9a44b",
  buttonGoldDark: "#8f7025",
  pantsBlack: "#232836",
  pantsFold: "#0d1017",
  pantsHighlight: "#373e52",
  shoeWhite: "#f2f4f8",
  shoeShade: "#b8bec9",
  sashWhite: "#e8edf4",

  // Back item & straps
  bagBlack: "#232834",
  bagDark: "#12151c",
  strapBlack: "#171a24",
  strapMetal: "#494f5e",
} as const;

/** Engine-compatible CharacterDef matching the hero's base palette. */
export const HERO_DEF: CharacterDef = {
  skin: HERO_COLORS.skin,
  hair: { style: "bald", color: HERO_COLORS.hairWhite, accent: HERO_COLORS.hairRed },
  outfit: {
    torso: { kind: "plain", color: HERO_COLORS.jacketWhite },
    sleeves: { color: HERO_COLORS.jacketWhite, length: 0.87 },
    legs: { color: HERO_COLORS.pantsBlack, shoes: HERO_COLORS.shoeWhite },
  },
};
