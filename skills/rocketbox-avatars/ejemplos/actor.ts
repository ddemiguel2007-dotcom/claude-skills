import * as THREE from "three";
import { voiceLevel, vozPista, vozT } from "../../engine/sound";
import { boca } from "./labios";

export type Mood = "talk" | "nervous" | "sad" | "deny" | "angry" | "firm";
export const MUJER = new Set(["sara", "irene", "mercedes", "beatriz", "rosa"]);

/** Gestos grabados con actores (Rocketbox): se encadenan mientras dura la frase, sin repetir el último. */
const DICE: Record<Mood, string[]> = {
  talk: ["habla1", "habla2", "habla4", "habla3"], nervous: ["nervioso1", "habla3", "nervioso2"], sad: ["triste1", "triste2"],
  deny: ["habla2", "firme1", "habla4"], angry: ["enfado1", "firme1"], firm: ["firme1", "habla2", "habla1"],
};
const OYE: Record<Mood, string[]> = {
  talk: ["escucha", "reposo", "reposo2"], nervous: ["escucha_nervioso", "reposo_nervioso", "escucha"], sad: ["escucha_triste", "reposo2"],
  deny: ["escucha", "reposo"], angry: ["escucha_enfado", "reposo"], firm: ["escucha", "reposo2"],
};
/** Cara de fondo según el ánimo; al callar pesa menos la tensión de las cejas y más la de la boca. */
const CARA: Record<Mood, Record<string, number>> = {
  talk: { pena: 0.08, sonrisa: 0.06, entorna: 0.08 }, nervous: { pena: 0.42, abre: 0.04, tristeza: 0.12, entorna: 0.1 }, sad: { pena: 0.65, tristeza: 0.34, entorna: 0.16, parpado: 0.1 },
  deny: { ceno: 0.22, tristeza: 0.16, cejaI: 0.1 }, angry: { ceno: 0.62, entorna: 0.24, nariz: 0.22 }, firm: { ceno: 0.14, cejaD: 0.1, entorna: 0.08 },
};
const azar = (a: number, b: number) => a + Math.random() * (b - a);
const Z = new THREE.Vector3(0, 0, 1), v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), v3 = new THREE.Vector3();
const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), q3 = new THREE.Quaternion(), UNO = new THREE.Quaternion();

/** Hueso que gira por animación y además recibe un ajuste nuestro encima. */
class Hueso {
  base = new THREE.Quaternion(); puesto = new THREE.Quaternion(); frente = new THREE.Vector3();
  o: THREE.Object3D;
  constructor(o: THREE.Object3D, raiz: THREE.Quaternion) {
    this.o = o;
    this.base.copy(o.quaternion); this.puesto.copy(o.quaternion);
    this.frente.copy(Z).applyQuaternion(raiz).applyQuaternion(o.getWorldQuaternion(q1).invert());
  }
  /** El mezclador no reescribe un hueso que no ha cambiado: sin esto, los ajustes se irían sumando y la postura se rompería. */
  suelta() { if (this.o.quaternion.equals(this.puesto)) this.o.quaternion.copy(this.base); else this.base.copy(this.o.quaternion); }
  gira(mundo: THREE.Quaternion) { // aplica un giro expresado en ejes del mundo
    this.o.parent!.getWorldQuaternion(q3);
    this.o.quaternion.premultiply(q3).premultiply(mundo).premultiply(q3.invert()).normalize();
    this.puesto.copy(this.o.quaternion); this.o.updateMatrixWorld(true);
  }
}

/** Da vida a un personaje: gestos, mirada, parpadeo, cejas y labios al ritmo de lo que dice. */
export class Actor {
  mezcla: THREE.AnimationMixer; clips = new Map<string, THREE.AnimationAction>();
  caras: THREE.SkinnedMesh[] = []; w: Record<string, number> = {}; vis: Record<string, number> = {};
  altura = 1.6; cabeza: Hueso; cuello: Hueso; ojos: Hueso[];
  modo: Mood = "talk"; ahora: THREE.AnimationAction | null = null; nombre = ""; t = 0; hablando = false; callado = 9;
  parpadeo = azar(1, 3); cierre = -1; doble = false; aparta = azar(3, 6); mira = new THREE.Vector2(); miraA = new THREE.Vector2(); sac = new THREE.Vector2(); sacT = 0;
  atento = 0; nivel = 0; media = 0; golpe = 0; ultimoGolpe = 0; ceja = 0; fase = azar(0, 9);

  m: THREE.Object3D;
  constructor(m: THREE.Object3D, anims: THREE.AnimationClip[]) {
    this.m = m;
    this.mezcla = new THREE.AnimationMixer(m);
    for (const c of anims) this.clips.set(c.name, this.mezcla.clipAction(c));
    m.updateWorldMatrix(true, true);
    const raiz = m.getWorldQuaternion(new THREE.Quaternion()), h = (n: string) => new Hueso((m.getObjectByName("Bip01_" + n) ?? m.getObjectByName("Bip01 " + n))!, raiz);
    this.cuello = h("Neck"); this.cabeza = h("Head"); this.ojos = [h("LEye"), h("REye")];
    m.traverse((o) => { const s = o as THREE.SkinnedMesh; if (s.morphTargetDictionary) { this.caras.push(s); for (const k in s.morphTargetDictionary) this.w[k] = 0; } });
    this.altura = this.cabeza.o.getWorldPosition(v1).y;
    this.cambia(OYE.talk[0], 0);
  }

  cambia(n: string, seg: number, desde = 0) {
    const a = this.clips.get(n); if (!a || a === this.ahora) return;
    a.reset().setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; a.time = desde; a.timeScale = azar(0.94, 1.04); a.setEffectiveWeight(1).play();
    if (this.ahora) { if (seg) a.crossFadeFrom(this.ahora, seg, false); else this.ahora.stop(); }
    this.ahora = a; this.nombre = n;
  }
  otro(l: string[]) { const c = l.filter((x) => x !== this.nombre && this.clips.has(x)); return c[Math.floor(Math.random() * c.length)] ?? l[0]; }

  /** Nueva respuesta: cambia el ánimo y, a veces, empieza con un gesto corto (niega, se encoge de hombros, piensa). */
  animo(m: Mood, beat: number) {
    if (import.meta.env.DEV) (window as unknown as { actor: Actor }).actor = this;
    this.modo = m; if (!beat) return;
    const r = Math.random();
    if (m === "deny") this.cambia(r < 0.6 ? "hombros" : "niega", 0.45);
    else if (m === "talk" && r < 0.25) this.cambia("asiente", 0.5);
    else this.cambia(this.otro(DICE[m]), 0.6);
    this.hablando = true; this.callado = 0;
  }

  paso(dt: number, cam: THREE.Camera, puede: boolean) {
    this.t += dt;
    for (const h of [this.cuello, this.cabeza, ...this.ojos]) h.suelta();
    const tv = puede ? vozT() : -1, dice = tv >= 0;
    // ---- cuerpo
    if (dice) this.callado = 0; else this.callado += dt;
    const activo = this.callado < 0.55;
    if (activo && !this.hablando) { this.hablando = true; this.cambia(this.otro(DICE[this.modo]), 0.6); }
    if (!activo && this.hablando && this.callado > 1.4) { this.hablando = false; this.cambia(this.otro(OYE[this.modo]), 1.1); }
    const a = this.ahora;
    if (a && a.time > a.getClip().duration - 0.85) this.cambia(this.otro((this.hablando ? DICE : OYE)[this.modo]), 0.8);
    this.mezcla.update(dt);
    this.m.updateMatrixWorld(true);

    // ---- acentos de la voz: suben las cejas y la cabeza marca la palabra
    const n = dice ? voiceLevel() : 0;
    this.nivel += (n - this.nivel) * Math.min(1, dt * 14); this.media += (this.nivel - this.media) * Math.min(1, dt * 1.6);
    if (dice && this.nivel > this.media * 1.45 + 0.04 && this.t - this.ultimoGolpe > 0.75) { this.ultimoGolpe = this.t; this.golpe = 1; if (Math.random() < 0.55) this.ceja = azar(0.35, 0.8); }
    this.golpe = Math.max(0, this.golpe - dt * 2.6); this.ceja = Math.max(0, this.ceja - dt * 1.1);

    // ---- mirada: a los ojos de quien pregunta, con descansos naturales
    this.aparta -= dt;
    if (this.aparta < 0) {
      const fuera = this.miraA.lengthSq() > 0, nerv = this.modo === "nervous", tri = this.modo === "sad";
      if (fuera) { this.miraA.set(0, 0); this.aparta = nerv ? azar(1.2, 3) : azar(3, 7); }
      else { this.miraA.set(azar(0.12, 0.34) * (Math.random() < 0.5 ? -1 : 1), tri || Math.random() < 0.6 ? azar(-0.32, -0.12) : azar(0.05, 0.16)); this.aparta = tri ? azar(1, 2.6) : nerv ? azar(0.5, 1.3) : azar(0.5, 1.2); }
      if (Math.random() < 0.5 && this.cierre < 0) this.cierre = 0; // al mover los ojos se suele parpadear
    }
    this.mira.lerp(this.miraA, Math.min(1, dt * 7));
    this.sacT -= dt; if (this.sacT < 0) { this.sacT = azar(0.35, 1.4); this.sac.set(azar(-0.022, 0.022), azar(-0.014, 0.014)); }
    this.atento += ((this.miraA.lengthSq() ? 0.45 : 0.75) - this.atento) * Math.min(1, dt * 2.5);
    const hacia = (h: Hueso, parte: number, max: number, dx: number, dy: number) => {
      h.o.getWorldPosition(v1); cam.getWorldPosition(v2).sub(v1).normalize();
      v2.applyAxisAngle(THREE.Object3D.DEFAULT_UP, dx); v3.crossVectors(THREE.Object3D.DEFAULT_UP, v2).normalize(); v2.applyAxisAngle(v3, -dy);
      v3.copy(h.frente).applyQuaternion(h.o.getWorldQuaternion(q1));
      q2.setFromUnitVectors(v3, v2); const ang = 2 * Math.acos(Math.min(1, Math.abs(q2.w)));
      h.gira(q1.copy(UNO).slerp(q2, ang > 1e-4 ? Math.min(parte, max / ang) : 0));
    };
    const s = this.t + this.fase;
    hacia(this.cuello, this.atento * 0.35, 0.3, this.mira.x * 0.3, this.mira.y * 0.3);
    hacia(this.cabeza, this.atento * 0.6, 0.35, this.mira.x * 0.5 + Math.sin(s * 0.37) * 0.03, this.mira.y * 0.5 + Math.sin(s * 0.53) * 0.02 - this.golpe * 0.05);
    for (const o of this.ojos) hacia(o, 1, 0.5, this.mira.x + this.sac.x, this.mira.y + this.sac.y);

    // ---- párpados
    this.parpadeo -= dt;
    if (this.parpadeo < 0) { this.cierre = 0; this.parpadeo = this.doble ? 0.25 : this.modo === "nervous" ? azar(1, 2.8) : azar(2, 5); this.doble = !this.doble && Math.random() < 0.15; }
    let ojo = 0; if (this.cierre >= 0) { this.cierre += dt; const c = this.cierre; ojo = c < 0.07 ? c / 0.07 : c < 0.11 ? 1 : c < 0.27 ? 1 - (c - 0.11) / 0.16 : 0; if (c >= 0.27) this.cierre = -1; }

    // ---- cara
    if (dice) boca(vozPista(), tv, this.vis); else for (const k in this.vis) this.vis[k] = 0;
    const f = CARA[this.modo], vivo = 0.85 + 0.15 * Math.sin(s * 0.9), fuerza = dice ? Math.min(1.1, 0.78 + this.nivel * 0.6) : 1;
    for (const k in this.w) {
      const forma = k.length === 2; // las posiciones de la boca tienen nombre de dos letras
      let x = forma ? (this.vis[k] ?? 0) * (k === "PP" || k === "FF" ? 1 : fuerza) : (f[k] ?? 0) * vivo;
      if (k === "pena") x += this.ceja * 0.3; if (k === "cejaI" || k === "cejaD") x += this.ceja * 0.45;
      if (dice && (k === "tristeza" || k === "sonrisa")) x *= 0.6;
      if (!dice && k === "aprieta") x += this.modo === "nervous" || this.modo === "angry" ? 0.22 : 0.05;
      const v = this.w[k] + (x - this.w[k]) * Math.min(1, dt * (forma ? 32 : 5)); this.w[k] = v;
    }
    const baja = Math.max(0, -this.mira.y) * 0.9;
    for (const c of this.caras) for (const k in c.morphTargetDictionary) c.morphTargetInfluences![c.morphTargetDictionary[k]] = k === "parpado" ? Math.min(1, Math.max(ojo, this.w[k] + baja)) : this.w[k];
  }
}
