// node guard_pack.mjs RAW_FOLDER OUT_FILE : reorder, squeeze with meshopt, then gzip. Layout: [u32 header length][json][streams].
import { readFileSync, writeFileSync } from "node:fs";
import { gzipSync } from "node:zlib";
import { createRequire } from "node:module";
const at = process.env.MESHOPT ?? "./node_modules/meshoptimizer/meshopt_encoder.js";
const m = await import(at.startsWith(".") ? at : "file:///" + at).catch(() => createRequire(import.meta.url)(at)), E = m.MeshoptEncoder ?? m.default?.MeshoptEncoder ?? m.default;
await E.ready; const [, , dir, out] = process.argv, head = JSON.parse(readFileSync(`${dir}/head.json`, "utf8")), streams = []; let total = 0; head.streams = {};
const put = (name, b) => { const pad = (4 - (b.length % 4)) % 4; head.streams[name] = [total, b.length]; streams.push(b, new Uint8Array(pad)); total += b.length + pad; };
for (const [name, [n, ni]] of Object.entries(head.parts)) {
  const raw = readFileSync(`${dir}/${name}.idx`), idx = new Uint32Array(raw.buffer.slice(raw.byteOffset, raw.byteOffset + ni * 4)), [map, used] = E.reorderMesh(idx, true, true); head.parts[name] = [used, ni]; put(`${name}.idx`, E.encodeIndexBuffer(new Uint8Array(idx.buffer), ni, 4));
  for (const [s, stride] of [["pos", 8], ["nor", 4], ["col", 4], ["lit", 4]]) { const v = readFileSync(`${dir}/${name}.${s}`), q = new Uint8Array(used * stride); for (let i = 0; i < n; i++) if (map[i] !== 0xffffffff) q.set(v.subarray(i * stride, i * stride + stride), map[i] * stride); put(`${name}.${s}`, E.encodeVertexBuffer(q, used, stride)); }
}
let j = Buffer.from(JSON.stringify(head)); j = Buffer.concat([j, Buffer.alloc((4 - (j.length % 4)) % 4, 32)]); const len = Buffer.alloc(4); len.writeUInt32LE(j.length); const all = Buffer.concat([len, j, ...streams.map((s) => Buffer.from(s))]), z = gzipSync(all, { level: 9 }); writeFileSync(out, z); console.log("raw", all.length, "file", z.length);
