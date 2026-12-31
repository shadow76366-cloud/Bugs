// Data contract for characters (cast.json). Shared by the browser engine and the Node validator.
import { z } from "zod";

const hex = z.string().regex(/^#[0-9a-fA-F]{6}$/, "expected a #rrggbb colour");
export const HAIR_STYLES = ["sidePart", "bob", "long", "ponytail", "tufts", "bun", "curly", "spikyTop", "bald", "beanie", "rainHat", "topHat", "messyWhite"] as const;

const torso = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal("plain"), color: hex }).strict(),
  z.object({ kind: z.literal("varsity"), color: hex, strip: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("stripes"), color: hex, color2: hex, bands: z.number().int().min(2).max(12).optional() }).strict(),
  z.object({ kind: z.literal("plaid"), color: hex, color2: hex }).strict(),
  z.object({ kind: z.literal("coat"), color: hex, trim: hex }).strict(),
  z.object({ kind: z.literal("hoodie"), color: hex, stripe: hex }).strict(), // plain hoodie with one stripe across the chest
]);

const humanFields = {
  skin: hex,
  hair: z.object({ style: z.enum(HAIR_STYLES), color: hex, accent: hex.optional() }).strict(),
  outfit: z.object({
    torso,
    sleeves: z.object({ color: hex, length: z.number().min(0).max(1).optional(), cuff: hex.optional() }).strict().optional(),
    legs: z.object({ color: hex, length: z.number().min(0).max(1).optional(), shoes: hex.optional() }).strict(),
  }).strict(),
};

export const humanDef = z.object({ kind: z.literal("human").optional(), ...humanFields }).strict();

/** the simple stand-in hero (blocky avatar, big clear eyes): drawn by the plain Avatar with bigEyes */
export const simpleHeroDef = z.object({ kind: z.literal("simpleHero"), ...humanFields }).strict();

/** a blocky pet (the dog): the engine draws it with DogAvatar instead of the human avatar */
export const dogDef = z.object({
  kind: z.literal("dog"),
  color: hex.optional(),
  accent: hex.optional(),
}).strict();

export const characterDef = z.union([dogDef, humanDef, simpleHeroDef]);
export const castFile = z.record(z.string().regex(/^[a-z][a-zA-Z0-9_]*$/), characterDef);
export type CharacterDef = z.infer<typeof characterDef>;
export type HumanDef = Omit<z.infer<typeof simpleHeroDef>, "kind"> & { kind?: "human" | "simpleHero" };
export type DogDef = z.infer<typeof dogDef>;
export type SimpleHeroDef = z.infer<typeof simpleHeroDef>;
export type CastFile = z.infer<typeof castFile>;
