// Texturas a medida (la cara a 2048, lo demás a 1024 o menos) + compresión meshopt.
// Uso: node optimiza-persona.mjs <entrada.glb> <salida.glb>        (vale también para las bibliotecas de gestos)
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { prune, dedup, resample, meshopt, quantize, reorder } from "@gltf-transform/functions";
import { MeshoptEncoder, MeshoptDecoder } from "meshoptimizer";
import sharp from "sharp";
const [, , src, dst] = process.argv;
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const doc = await io.read(src);
const root = doc.getRoot();
for (const t of root.listTextures()) {
  const n = t.getName().toLowerCase(), nor = n.includes("normal"), head = n.includes("head");
  const w = head && !nor ? 2048 : nor && !head ? 768 : 1024;
  t.setImage(await sharp(t.getImage()).resize(w, w, { fit: "inside", withoutEnlargement: true }).webp({ quality: head && !nor ? 80 : nor ? 78 : 78, alphaQuality: 90, effort: 5 }).toBuffer()).setMimeType("image/webp");
}
// gafas: en el original el alfa viene al revés (cristal opaco, montura invisible)
for (const m of root.listMaterials()) if (m.getName().includes("glasses")) {
  const t = m.getBaseColorTexture(), { data, info } = await sharp(t.getImage()).ensureAlpha().raw().toBuffer({ resolveWithObject: true });

  for (let i = 3; i < data.length; i += 4) data[i] = 255 - data[i];
  t.setImage(await sharp(data, { raw: info }).webp({ quality: 85, alphaQuality: 95 }).toBuffer()); m.setAlphaMode("BLEND");
}
if (root.listTextures().length) doc.createExtension(ALL_EXTENSIONS.find((e) => e.EXTENSION_NAME === "EXT_texture_webp")).setRequired(true);
// los gestos solo giran huesos: fuera traslaciones y escalas (menos la altura de la pelvis)
for (const a of root.listAnimations()) for (const c of a.listChannels()) {
  const p = c.getTargetPath(), n = c.getTargetNode()?.getName() ?? "";
  if (/Eye|Lip|lip|Mouth|Jaw|Tongue|Masseter|Caninus|Cheek|Nose|brow|^Bip01$|Nub/.test(n) || p === "scale" || (p === "translation" && !n.includes("Pelvis"))) { const s = c.getSampler(); c.dispose(); s?.dispose(); }
}
await doc.transform(dedup(), resample({ tolerance: 0.002 }), prune({ keepLeaves: true }), meshopt({ encoder: MeshoptEncoder, level: "medium", quantizePosition: 14, quantizeNormal: 8 }));
await io.write(dst, doc);
console.log(dst, root.listMeshes().map((m) => m.getName() + ":" + m.listPrimitives().map((p) => p.listTargets().length)).join(" "), root.listAnimations().length);
