/** Qué forma pone la boca en cada instante: pistas medidas sobre las grabaciones o, si no hay voz, deducidas del texto. */
export type Ev = [forma: string, t: number];

/** "PP12 AA18 __40" → [["PP",0.12],["AA",0.18],["",0.40]] */
export const leePista = (s: string): Ev[] => s.split(" ").filter(Boolean).map((x) => [x.slice(0, 2) === "__" ? "" : x.slice(0, 2), +x.slice(2) / 100]);

const LETRA: Record<string, string> = { a: "AA", e: "EE", i: "II", y: "II", o: "OO", u: "UU", p: "PP", b: "PP", v: "PP", m: "PP", f: "FF", t: "DD", d: "DD", k: "KK", g: "KK", j: "KK", q: "KK", x: "SS", s: "SS", z: "TH", l: "NN", n: "NN", r: "RR" };
/** El castellano se lee casi como se escribe: basta con unas pocas reglas. */
export function pistaDeTexto(texto: string): Ev[] {
  const s = texto.toLowerCase().normalize("NFD").replace(/n\u0303/g, "ñ").replace(/[\u0300-\u036f]/g, "");
  const out: Ev[] = []; let t = 0.12;
  for (let i = 0; i < s.length; i++) {
    const c = s[i], d = s[i + 1];
    if (/[.!?…:]/.test(c)) { if (out.length) { out.push(["", t]); t += 0.38; } continue; }
    if (c === "," || c === ";") { out.push(["", t]); t += 0.2; continue; }
    if (c === "h" || (c === "u" && /[qg]/.test(s[i - 1] ?? "") && /[ei]/.test(d ?? ""))) continue;
    const f = c === "c" ? (d === "h" ? "CH" : /[ei]/.test(d ?? "") ? "TH" : "KK") : c === "ñ" ? "NN" : (c === "l" && d === "l") ? "II" : LETRA[c];
    if (!f || (c === "l" && s[i - 1] === "l")) continue;
    out.push([f, t]); t += /[aeiou]/.test(c) ? 0.085 : 0.06;
  }
  out.push(["", t + 0.05]);
  return out;
}

const VOCAL = new Set(["AA", "EE", "II", "OO", "UU"]);
const suave = (x: number) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };

/** Peso de cada forma en el instante t. La boca se adelanta un poco al sonido y pasa de una forma a otra sin saltos. */
export function boca(p: Ev[], t: number, w: Record<string, number>) {
  for (const k in w) w[k] = 0;
  t += 0.02;
  let a = 0, b = p.length - 1; if (b < 0 || t < p[0][1] - 0.1) return;
  while (a < b) { const m = (a + b + 1) >> 1; if (p[m][1] <= t) a = m; else b = m - 1; }
  const pon = (e: Ev | undefined, v: number) => { if (e?.[0] && v > 0) w[e[0]] = Math.min(1, (w[e[0]] ?? 0) + v * (e[0] === "AA" ? 0.6 : VOCAL.has(e[0]) ? 0.8 : e[0] === "PP" || e[0] === "FF" ? 1 : 0.62)); };
  if (p[a][1] > t) { pon(p[0], suave(1 - (p[0][1] - t) / 0.1)); return; }
  const e = p[a], s = p[a + 1], hasta = s ? s[1] - t : 9, paso = s ? Math.min(0.11, Math.max(0.045, (s[1] - e[1]) * 0.75)) : 0.1;
  const k = s ? suave(1 - hasta / paso) : 0;
  // una vocal larga se relaja; una consonante no se queda clavada
  const lleva = t - e[1], cae = VOCAL.has(e[0]) ? 1 - 0.35 * suave((lleva - 0.12) / 0.25) : 1 - 0.7 * suave((lleva - 0.08) / 0.16);
  pon(e, (1 - k) * cae); pon(s, k);
}
