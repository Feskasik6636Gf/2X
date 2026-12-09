// Character performances for the potato film. Frames are local to the shot; W(shot, t) converts a word time (s) to a frame.
import { Key, Ease } from "./rig";
import { Look } from "./person";
import { KPLAN } from "./kplan";

export type KTrack = { look: Look; frames: number; seed: number; blinks: number[]; keys: Key[]; wide?: number; scale?: number };
const k = (f: number, s: Key["s"], e: Ease = "io"): Key => ({ f, e, s });
const W = (shot: string, t: number) => Math.max(0, Math.round((t - KPLAN[shot].t0) * 30));
const N = (shot: string) => KPLAN[shot].frames;

// ---------- looks ----------
export const KING: Look = { seed: 91, coat: "#2c3e6e", cuffs: "#c0392b", star: true, hair: "wig", wigColor: "#d9d7df", hat: "tricorn", prop: "cane", trousers: "#d9c48a", bodyW: 240, bodyH: 420 };
const soldier = (i: number, prop: Look["prop"] = "musket"): Look => ({ seed: 300 + i * 3, coat: "#2f4a8a", cuffs: "#c0392b", belts: true, hat: "tricorn", prop, trousers: "#efe6cf", hair: "side", hairColor: "#9a96a2", mustache: i % 3 === 0, bodyW: 232 + ((i * 13) % 30), bodyH: 420 + ((i * 17) % 40) });
const PASTEL = ["#e8a0b4", "#9ec7d8", "#c8b6e2", "#e6d39a", "#a8d8b0", "#f0b890"];
const courtier = (i: number, prop: Look["prop"] = "none"): Look => {
  const woman = i % 3 === 2;
  return { seed: 400 + i * 5, coat: PASTEL[i % PASTEL.length], cuffs: "#f6f1e6", hair: "wig", wigColor: ["#f4f2f6", "#e8e2ea", "#f0ece0"][i % 3], trousers: "#f0e8d8", skirt: woman ? PASTEL[(i + 2) % PASTEL.length] : undefined, prop, bodyW: 230 + ((i * 29) % 60), bodyH: 400 + ((i * 31) % 60) };
};
const PCOAT = ["#7a5a3a", "#6b6a5a", "#8a6a4a", "#5a4a3a", "#7a3a2a", "#5a6a4a", "#6a5a6a", "#8a7a5a"];
const PHAIR = ["#3e2c22", "#c48a3a", "#5a3a28", "#2e2630", "#8a6a4a", "#9a96a2"];
export const peasant = (i: number, prop: Look["prop"] = "none", o: Partial<Look> = {}): Look => {
  const woman = i % 3 === 1;
  return {
    seed: 500 + i * 7, coat: PCOAT[i % PCOAT.length], vest: woman ? undefined : "#e6dcc6", trousers: "#4a3a2e", prop,
    hair: woman ? "none" : (["side", "side", "bald", "curly"] as const)[i % 4], hairColor: PHAIR[(i * 5) % PHAIR.length],
    hat: woman ? "none" : (["cap", "none", "cap", "none"] as const)[(i >> 1) % 4], skirt: woman ? ["#8a4a3a", "#4a5a7a", "#6a6a3a", "#7a4a6a"][i % 4] : undefined,
    kerchief: woman ? ["#c0392b", "#e8d8a8", "#3a6a9a", "#e8a040"][i % 4] : undefined, apron: woman ? "#efe6d2" : undefined,
    mustache: !woman && i % 4 === 0, beard: !woman && i % 5 === 3 ? "wedge" : "none",
    bodyW: 220 + ((i * 37) % 55), bodyH: 390 + ((i * 53) % 70), ...o,
  };
};
const kid = (i: number, o: Partial<Look> = {}): Look => ({ ...peasant(i, "none"), headR: 165, bodyW: 170, bodyH: 260, mustache: false, beard: "none", ...o });
const historian = (i: number): Look => ({ seed: 700 + i * 9, coat: i ? "#4a3f5a" : "#3a4a5a", vest: "#f2f0ea", tie: i ? "#c0392b" : "#2f9ca2", glasses: true, hair: i ? "bald" : "side", hairColor: "#8a8a92", mustache: i === 1, trousers: "#2e2a33", prop: "book" });

// ---------- acting helpers ----------
const talk = (a: number, b: number, amp = 0.35): Key[] => {
  const ks: Key[] = [];
  for (let f = a, i = 0; f <= b; f += 4, i++) ks.push(k(f, { mOpen: i % 2 ? 0.05 : amp + 0.1 * Math.sin(i * 1.7) }));
  ks.push(k(b + 4, { mOpen: 0 })); return ks;
};
const laugh = (a: number, b: number, amp = 1): Key[] => {
  const ks: Key[] = [k(a, { lid: 1, mSmile: 0.9 * amp, browLY: 0.4, browRY: 0.4 }, "back")];
  for (let f = a, i = 0; f <= b; f += 4, i++) ks.push(k(f, { mOpen: i % 2 ? 0.35 * amp : 0.75 * amp, bob: i % 2 ? 0 : -10 * amp, headTilt: 0.12 + (i % 2 ? 0.08 : -0.12) * amp, sq: i % 2 ? 1 : 0.96 }));
  ks.push(k(b + 6, { mOpen: 0.15, bob: 0, headTilt: 0.12, sq: 1, lid: 0.45 })); return ks;
};
const shake = (a: number, b: number, amp = 0.35): Key[] => { const ks: Key[] = []; for (let f = a, i = 0; f <= b; f += 5, i++) ks.push(k(f, { turn: i % 2 ? amp : -amp })); ks.push(k(b + 5, { turn: 0.1 })); return ks; };
const nod = (a: number, b: number): Key[] => { const ks: Key[] = []; for (let f = a, i = 0; f <= b; f += 5, i++) ks.push(k(f, { headTilt: i % 2 ? 0.12 : 0.32, bob: i % 2 ? 0 : 4 })); return ks; };
const chew = (a: number, b: number): Key[] => { const ks: Key[] = []; for (let f = a, i = 0; f <= b; f += 3, i++) ks.push(k(f, { mOpen: i % 2 ? 0.0 : 0.25, headSq: i % 2 ? 1 : 1.03 })); return ks; };
const walk = (a: number, b: number, cycles: number): Key[] => [k(a, { walk: 0.001 }, "lin"), k(b, { walk: cycles }, "lin"), k(b + 1, { walk: 0 }, "hold")];
const dig = (a: number, b: number): Key[] => { const ks: Key[] = []; for (let f = a, i = 0; f <= b; f += 9, i++) ks.push(k(f, { shR: i % 2 ? 0.9 : 0.3, elR: i % 2 ? 0.2 : -0.3, lean: i % 2 ? -0.04 : 0.18, propRot: i % 2 ? -0.3 : 0.25 })); return ks; };

const ANGRY = { browLT: -0.8, browRT: -0.8, browLY: -0.3, browRY: -0.3, mSmile: -0.55, lid: 0.45 };
const SAD = { browLT: 0.7, browRT: 0.7, browLY: 0.2, browRY: 0.2, mSmile: -0.45, lid: 0.6 };
const SURPRISE = { wide: 1.0, browLY: 0.8, browRY: 0.8, mOpen: 0.45, lid: 0 };
const SMUG = { lid: 0.55, mSmile: 0.6, mSkew: 0.55, browRY: 0.55, browLY: -0.1 };
const SUSPICIOUS = { lid: 0.62, browLT: -0.5, browRT: 0.2, browRY: 0.4, mSkew: -0.4, mSmile: -0.1 };
const CROSSED = { shL: 0.65, elL: 1.95, shR: 0.65, elR: 1.95 };
const HAPPY = { lid: 0.3, mSmile: 0.75, browLY: 0.3, browRY: 0.3 };

const T: Record<string, KTrack> = {};
const add = (name: string, look: Look, keys: Key[], o: Partial<KTrack> = {}) => { const shot = name.slice(0, 3); const sid = Object.keys(KPLAN).find((s) => s.startsWith(shot))!; T[name] = { look, frames: N(sid), seed: (look.seed * 7) % 97, blinks: o.blinks ?? [Math.round(20 + (look.seed % 30)), Math.round(80 + (look.seed % 40))], keys, ...o }; };

// ===== k01 hook: the king posts soldiers at the potato field; at "велел" they snap to face away =====
{
  const S = "k01_hook";
  add("k01_king", KING, [
    k(0, { ...SMUG, lookX: 0.2, turn: 0.2, shL: 0.3, elL: 0.2 }),
    k(W(S, 0.5), { shL: 2.1, elL: 0.15, lookX: -0.8, turn: -0.35, mSmile: 0.3 }, "back"),
    ...talk(W(S, 0.1), W(S, 1.9), 0.3),
    k(W(S, 2.44), { shL: 2.7, elL: -0.5, lookX: 0, turn: 0.1, browLY: 0.6, browRY: 0.6, lid: 0.3 }, "back"),
    ...talk(W(S, 2.5), W(S, 3.9), 0.32),
    k(W(S, 3.44), { shL: 1.6, elL: 0.3, turn: 0.5, lookX: 1.0 }, "back"),
    k(W(S, 4.1), { ...SMUG, shL: 0.4, elL: 0.3, lookX: 0.2, turn: 0.15, mOpen: 0 }),
  ], { blinks: [40, 120] });
  for (let i = 0; i < 5; i++) {
    const tf = W(S, 3.44) + (i % 3) * 2, side = i % 2 ? 1 : -1;
    add(`k01_s${i}`, soldier(i), [
      k(0, { turn: -side * 0.9, lookX: -side * 1.0, lookY: -0.3, lid: 0.35, mSmile: 0.1 }),
      k(W(S, 1.3), { wide: 0.6, lookX: -side * 1.1, lookY: -0.4, mSmile: 0.3, browLY: 0.4, browRY: 0.4 }),
      k(tf - 4, { sq: 1.03, wide: 0 }),
      k(tf + 4, { turn: side * 0.95, lookX: side * 1.2, lookY: -0.5, lid: 0.25, mSmile: 0, mOpen: 0, sq: 1.05, headTilt: 0.02, browLY: 0.5, browRY: 0.5 }, "back"),
      k(tf + 14, { sq: 1, headTilt: 0.06 }),
    ], { scale: 1.2 });
  }
}

// ===== k02 court: courtiers roar with laughter; the middle one holds the potato on a silver platter =====
{
  const S = "k02_court";
  for (let i = 0; i < 6; i++) {
    const plat = i === 2;
    const keys: Key[] = [k(0, { lid: 0.4, mSmile: 0.2, turn: (i % 3 - 1) * 0.3 }), ...laugh(W(S, 5.0) + i * 2, W(S, 6.4) + i * 2, 0.9)];
    if (plat) keys.push(k(0, { shR: 1.15, elR: 1.35 }), k(W(S, 6.6), { ...SMUG, mOpen: 0, lookX: 0.2 }, "back"), ...talk(W(S, 5.9), W(S, 8.0), 0.35), k(W(S, 7.3), { browRY: 0.9, browLY: 0.1, browRT: 0.3, lookX: 0, turn: 0.1 }, "back"));
    else keys.push(...laugh(W(S, 7.1) + i * 2, W(S, 8.4), 1.0), k(W(S, 5.3), { shL: 2.2, elL: 1.2 }), k(W(S, 6.8), { shL: 1.2, elL: 2.2, lean: (i % 2 ? 0.06 : -0.06) }));
    add(`k02_c${i}`, courtier(i, plat ? "platter" : "none"), keys, { scale: 1.2 });
  }
}

// ===== k03 famine: grey village, empty bowls, sad people =====
{
  const S = "k03_famine";
  for (let i = 0; i < 4; i++) add(`k03_p${i}`, i === 3 ? kid(3) : peasant(i + 10), [k(0, { ...SAD, lookY: 0.4, turn: (i - 1.5) * 0.25 }), k(W(S, 10.1), { lid: 0.75, headTilt: 0.28, sq: 0.95 }), k(W(S, 11.4), { lookX: -0.6, lookY: -0.3 })], { scale: 1.1 });
}

// ===== k05 family: steaming pot, happy family =====
{
  const S = "k05_family";
  const looks = [peasant(20), peasant(22), kid(23), kid(24, { hair: "curly", hairColor: "#c48a3a" })];
  looks.forEach((l, i) => add(`k05_f${i}`, { ...l, prop: i === 2 ? "potato" : "none" }, [k(0, { ...HAPPY, turn: (i % 2 ? -0.3 : 0.3) }), ...(i < 2 ? chew(4, 40) : chew(8, 44)), k(W(S, 14.6), { ...HAPPY, mSmile: 0.95, lid: 0.15 }, "back"), ...(i === 2 ? [k(6, { shR: 2.0, elR: 0.6 }, "back")] : [])], { scale: 1.1 }));
}

// ===== k06 square: ring of scowling peasants around one potato =====
{
  const S = "k06_square";
  for (let i = 0; i < 8; i++) add(`k06_p${i}`, peasant(30 + i), [
    k(0, { lid: 0.4, lookY: 0.6, ...CROSSED }), k(W(S, 16.4) + i, { ...SUSPICIOUS, lookY: 0.5, ...CROSSED }),
    k(W(S, 17.9) + (i % 3), { ...ANGRY, lookY: 0.4, sq: 0.97, headTilt: 0.2, ...CROSSED }, "back"),
    ...(i === 3 ? [k(W(S, 18.4), { mOpen: 0.4, lean: -0.05 }), k(W(S, 18.6), { mOpen: 0, lean: 0.03 })] : []),
  ], { scale: 1.0 });
}

// ===== k07 yard: bites the potato, grimaces, spits, throws it; the dog sniffs and turns away =====
{
  const S = "k07_kitchen";
  const b = W(S, 19.6), g1 = W(S, 19.88), sp = W(S, 20.76), th = W(S, 21.3);
  add("k07_hans", peasant(41, "potato", { hat: "cap", mustache: true, hair: "side" }), [
    k(0, { shR: 1.6, elR: 1.0, ...SUSPICIOUS, lookX: 0.6, lookY: -0.2 }),
    ...talk(4, b - 6, 0.3),
    k(b, { shR: 2.0, elR: 2.0, mOpen: 0.5, lookX: 0.4, lid: 0.4 }, "io"), k(b + 5, { mOpen: 0, propK: 0.8, sq: 0.97 }, "io"),
    ...chew(b + 6, g1 + 4),
    k(g1 + 6, { lid: 0.95, browLT: -0.9, browRT: -0.9, browLY: -0.4, browRY: -0.4, mSmile: -0.9, mOpen: 0.15, headSq: 0.9, sweat: 1, shR: 1.4, elR: 1.2 }, "back"),
    k(sp, { mOpen: 0.7, lean: -0.08, headTilt: -0.1, lid: 0.6, wide: 0 }, "back"), k(sp + 8, { mOpen: 0.1, lean: 0.02, headTilt: 0.16 }),
    ...talk(sp + 10, th - 4, 0.4),
    k(th, { shR: 2.6, elR: 0.2 }, "back"), k(th + 6, { shR: 0.5, elR: 0.4, propOn: 0 }, "io"),
    k(th + 12, { ...ANGRY, lookY: 0.6, lookX: -0.4, ...CROSSED }),
    k(W(S, 22.4), { ...SURPRISE, lookY: 0.6, lookX: -0.6, ...CROSSED }, "back"),
  ], { blinks: [30], scale: 1.4 });
}

// ===== k09 ditch: peasants hurl sacks into the ditch =====
{
  const S = "k09_ditch";
  for (let i = 0; i < 3; i++) {
    const t = [W(S, 25.9), W(S, 26.3), W(S, 26.85)][i];
    add(`k09_p${i}`, peasant(50 + i, "sack"), [
      k(0, { ...ANGRY, shR: 1.2, elR: 1.6, lookY: 0.7 }), k(t - 8, { shR: 2.2, elR: 1.2, lean: -0.08, sq: 1.04 }),
      k(t, { shR: 1.6, elR: -0.2, lean: 0.12, sq: 0.95, mOpen: 0.5 }, "back"), k(t + 2, { propOn: 0 }, "hold"), k(t + 10, { shR: 0.4, elR: 0.3, lean: 0, mOpen: 0, ...CROSSED }),
    ], { scale: 1.2 });
  }
}

// ===== k10 decree: herald reads the order; peasants shake their heads =====
{
  const S = "k10_decree";
  add("k10_herald", soldier(9, "scroll"), [k(0, { shR: 2.1, elR: 0.9, lookX: 0.5, lookY: -0.2, ...ANGRY, mSmile: -0.2 }), ...talk(2, W(S, 28.7), 0.45), k(W(S, 27.76), { shL: 2.6, elL: 0.3, browLT: -0.9, browRT: -0.9 }, "back"), k(W(S, 28.9), { shL: 0.4, elL: 0.2 })], { scale: 1.3 });
  for (let i = 0; i < 5; i++) add(`k10_p${i}`, peasant(60 + i), [k(0, { ...SUSPICIOUS, ...CROSSED, lookY: -0.3 }), k(W(S, 28.9), { ...ANGRY, ...CROSSED }), ...shake(W(S, 29.0) + i * 2, W(S, 30.0), 0.4)], { scale: 1.0 });
}

// ===== k11 study: the tired king among the decrees, then the idea =====
{
  const S = "k11_study";
  add("k11_king", { ...KING, prop: "none" }, [
    k(0, { ...SAD, lid: 0.7, shL: 2.3, elL: 2.4, headTilt: 0.3 }), ...shake(W(S, 30.95), W(S, 31.4), 0.25),
    k(W(S, 31.96), { lid: 0.2, wide: 0.6, shL: 0.5, elL: 0.3, headTilt: 0.1, lookY: -0.5, browLY: 0.6, browRY: 0.6, mSmile: 0 }, "back"),
    k(W(S, 32.48), { ...SMUG, wide: 0, lookX: 0.4, lookY: 0, shR: 2.7, elR: 0.2, turn: 0.25 }, "back"),
    ...talk(W(S, 32.5), W(S, 33.1), 0.25),
  ], { blinks: [10], scale: 1.4 });
}

// ===== k12 day->night: guards stand round the field, then march off =====
{
  const S = "k12_daynight";
  for (let i = 0; i < 6; i++) add(`k12_s${i}`, soldier(i + 20), [k(0, { lid: 0.35, turn: (i % 2 ? 0.4 : -0.4) }), k(W(S, 36.6) + i * 2, { turn: 0.9, lookX: 1.0 }), ...walk(W(S, 36.9) + i * 2, N(S), 4)], { scale: 0.9 });
}

// ===== k13 peek: peasants peep over the hedge =====
{
  const S = "k13_peek";
  for (let i = 0; i < 4; i++) add(`k13_p${i}`, peasant(70 + i), [k(0, { ...SUSPICIOUS, lookX: (i - 1.5) * 0.3, lookY: 0.1 }), k(W(S, 38.2) + i * 2, { lid: 0.55, lookX: 0.0, wide: 0.3 }), k(W(S, 39.1), { lookY: -0.7, lookX: 0.4, shR: 2.6, elR: 2.5, mSkew: 0.5, browRY: 0.7 }, "back"), ...talk(W(S, 39.2), W(S, 39.6), 0.2)], { scale: 1.1 });
  add("k13_s0", soldier(31), [k(0, { lid: 0.3, turn: 0.2 })], { scale: 0.9 });
  add("k13_s1", soldier(32), [k(0, { lid: 0.3, turn: -0.2 })], { scale: 0.9 });
}

// ===== k14 vault: two guards flank the potato on its cushion =====
{
  const S = "k14_vault";
  for (let i = 0; i < 2; i++) add(`k14_g${i}`, soldier(40 + i), [k(0, { lid: 0.3, mSmile: -0.1, browLT: -0.4, browRT: -0.4 }), k(W(S, 42.3), { ...SURPRISE, mOpen: 0.1, lookX: i ? 0.8 : -0.8 }, "back")], { scale: 1.1 });
}

// ===== k15 feast: nobles stuff themselves with potatoes; the king roars =====
{
  const S = "k15_feast";
  for (let i = 0; i < 4; i++) add(`k15_n${i}`, courtier(i + 6, "potato"), [k(0, { ...HAPPY, shR: 1.9, elR: 1.6 }), ...chew(2, N(S) - 4), k(W(S, 44.6) + i * 3, { shR: 2.2, elR: 2.2, lid: 0.9, mSmile: 0.9 }, "back")], { scale: 1.0 });
  add("k15_king", { ...KING, prop: "potato" }, [k(0, { ...SMUG, shR: 2.0, elR: 1.6 }), ...laugh(W(S, 45.0), N(S) - 6, 1.0)], { scale: 1.1 });
}

// ===== k16 climb: one peasant sneaks over the fence =====
{
  const S = "k16_climb";
  const c = W(S, 46.8);
  add("k16_p", peasant(80, "sack"), [k(0, { ...SUSPICIOUS, lookX: -0.8, shR: 1.0, elR: 1.4 }), k(c - 10, { lookX: 0.8 }), k(c, { lean: -0.35, sq: 0.9, shL: 2.6, elL: 0.6, wide: 0.5, lookX: 0 }, "io"), k(c + 12, { lean: 0.2, sq: 1.05 }, "io"), k(c + 20, { lean: 0, sq: 1, shL: 0.4, elL: 0.2, ...SMUG }, "io")], { scale: 1.3, wide: 300 });
}

// ===== k17 lanterns: dozens of people with lanterns on the field =====
{
  const S = "k17_lanterns";
  for (let i = 0; i < 6; i++) add(`k17_p${i}`, peasant(90 + i, "lantern"), [k(0, { ...SUSPICIOUS, lookX: (i % 3 - 1) * 0.7, shR: 1.3, elR: 0.6, propK: 1 }), ...walk(4, N(S), 3)], { scale: 0.8 });
}

// ===== k18 dig: spade work, sacks carried home =====
{
  const S = "k18_dig";
  add("k18_digger", peasant(100, "spade", { hat: "cap" }), [k(0, { ...SMUG, lookY: 0.6, lean: 0.1 }), ...dig(2, N(S) - 4)], { scale: 1.3 });
  for (let i = 0; i < 4; i++) add(`k18_c${i}`, peasant(101 + i, "sack"), [k(0, { ...HAPPY, shR: 2.3, elR: 2.2, lookX: 0.6 }), ...walk(0, N(S), 3.5)], { scale: 0.9 });
}

// ===== k19 gardens: each planting in secret, glancing at the neighbours =====
{
  const S = "k19_gardens";
  for (let i = 0; i < 4; i++) {
    const d = W(S, 53.74) + i * 3;
    add(`k19_p${i}`, peasant(110 + i, "potato"), [k(0, { lean: 0.35, sq: 0.95, shR: 0.4, elR: 0.1, lookY: 0.7, lid: 0.45 }), k(W(S, 52.6) + i * 2, { lean: 0.42, shR: 0.2, elR: 0.0 }), k(W(S, 53.2) + i * 2, { lean: 0.32, propOn: 0 }, "hold"), k(d, { lean: 0.08, sq: 1, ...SUSPICIOUS, lookX: -1.1, turn: -0.5 }, "back"), k(d + 12, { lookX: 1.1, turn: 0.5 }, "io"), k(d + 22, { lookX: 0, turn: 0, lid: 0.5, mSmile: 0.2 })], { scale: 1.0 });
  }
}

// ===== k20 away: two soldiers very honestly look away while sacks pass behind them =====
{
  const S = "k20_away";
  for (let i = 0; i < 2; i++) { const sd = i ? 1 : -1; add(`k20_s${i}`, soldier(50 + i, i ? "lantern" : "musket"), [k(0, { turn: sd * 0.6, lookX: sd * 0.9, lookY: -0.6, lid: 0.5, mOpen: 0.12, mWide: 0.5, propK: 1 }), k(W(S, 55.34), { lid: 0.85, mSmile: 0.2, mOpen: 0.15, mWide: 0.45 }), k(W(S, 56.4) + i * 2, { turn: sd * 1.0, lookX: sd * 1.3, lookY: -0.8, headTilt: 0.12 + sd * 0.12 }, "back"), ...nod(W(S, 55.0), W(S, 55.6))], { scale: 1.3 }); }
  for (let i = 0; i < 3; i++) add(`k20_p${i}`, peasant(120 + i, "sack"), [k(0, { ...SUSPICIOUS, shR: 2.3, elR: 2.2, lookX: 1.0, sq: 0.94 }), ...walk(0, N(S), 4)], { scale: 0.9 });
}

// ===== k21 years later: the village thrives =====
{
  const S = "k21_years";
  for (let i = 0; i < 5; i++) add(`k21_p${i}`, i > 2 ? kid(130 + i) : peasant(130 + i, i === 1 ? "potato" : "none"), [k(0, { ...HAPPY, turn: (i - 2) * 0.2 }), ...(i < 3 ? chew(10 + i * 3, 70) : []), k(W(S, 61.0), { ...HAPPY, mSmile: 0.95, lid: 0.2 }, "back"), ...(i > 2 ? [k(30, { shL: 2.6, elL: 0.2, shR: 2.6, elR: 0.2, bob: -16 }, "back"), k(40, { bob: 0 }), k(50, { bob: -16 }), k(60, { bob: 0, shL: 0.4, shR: 0.4 })] : [])], { scale: 1.0 });
}

// ===== k22 smug villagers =====
{
  const S = "k22_smug";
  for (let i = 0; i < 4; i++) add(`k22_p${i}`, peasant(140 + i, i % 2 ? "potato" : "none"), [k(0, { ...SMUG, turn: (i - 1.5) * 0.3, shR: i % 2 ? 1.7 : 0.3, elR: i % 2 ? 1.2 : 0.1 }), ...laugh(W(S, 62.4) + i * 2, W(S, 63.0) + i * 2, 0.6), k(W(S, 63.28), { ...SMUG, lid: 0.6, mSmile: 0.8, lookX: 0, turn: 0.1, ...(i === 0 ? { shL: 2.2, elL: -0.2 } : {}) }, "back")], { scale: 1.1 });
}

// ===== k23 terrace: the king lowers the telescope and says nothing =====
{
  const S = "k23_terrace";
  add("k23_king", { ...KING, prop: "telescope" }, [k(0, { shR: 2.2, elR: 2.0, lookX: 0.9, lid: 0.6 }), k(W(S, 64.6), { shR: 0.8, elR: 0.6, lookX: 0, ...SMUG, mSmile: 0.45 }, "back")], { blinks: [], scale: 1.4 });
}

// ===== k24 grave: two historians argue over the potatoes on Frederick's grave =====
{
  const S = "k24_grave";
  add("k24_h0", historian(0), [k(0, { shR: 1.4, elR: 1.0, ...ANGRY, mSmile: -0.2, turn: 0.4, lookX: 0.8 }), ...talk(4, 44, 0.45), k(W(S, 66.4), { shR: 2.3, elR: 0.6 }, "back"), k(W(S, 67.1), { shR: 1.4, elR: 1.0 })], { scale: 1.2 });
  add("k24_h1", historian(1), [k(0, { shL: 0.4, ...SUSPICIOUS, turn: -0.4, lookX: -0.8 }), ...talk(48, 84, 0.4), k(W(S, 66.9), { shL: 2.7, elL: -0.4, browLY: 0.7, browLT: -0.5 }, "back"), ...shake(W(S, 66.0), W(S, 66.6), 0.3)], { scale: 1.2 });
}

// ===== k26 final: soldiers look away, a peasant tiptoes past with a potato, the king turns to us =====
{
  const S = "k26_final";
  for (let i = 0; i < 3; i++) { const sd = i % 2 ? 1 : -1; add(`k26_s${i}`, soldier(i), [k(0, { turn: sd * 0.95, lookX: sd * 1.2, lookY: -0.5, lid: 0.3, browLY: 0.5, browRY: 0.5 })], { scale: 1.1 }); }
  add("k26_sneak", peasant(150, "potato"), [k(0, { ...SUSPICIOUS, shR: 1.9, elR: 1.6, lookX: 0.9, sq: 0.92 }), ...walk(0, W(S, 71.5), 5), k(W(S, 72.2), { ...SMUG, lookX: 0, turn: 0.1, sq: 1 }, "back")], { scale: 1.1 });
  add("k26_king", KING, [k(0, { lookX: 0.9, turn: 0.5, lid: 0.5, mSmile: 0.2 }), ...talk(W(S, 70.0), W(S, 70.9), 0.2), k(W(S, 71.36), { lookX: 0, turn: 0.15, ...SMUG }, "back"), k(W(S, 72.2), { lid: 0.75, mSmile: 0.8, mSkew: 0.7, browRY: 0.8, headTilt: 0.22 }, "back")], { blinks: [], scale: 1.4 });
}

export const K_TRACKS = T;
