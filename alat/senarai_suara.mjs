// Kumpul semua ayat yang dibaca dalam game -> suara/senarai.json  (node alat/senarai_suara.mjs ringkas/index.html ringkas/suara)
import fs from 'fs';
const [,, html, outDir] = process.argv;
const s = fs.readFileSync(html, 'utf8');
const js = [...s.matchAll(/<script>([\s\S]*?)<\/script>/g)].pop()[1];
const a = js.indexOf('const SC='), b = js.indexOf(';', js.indexOf('const SERIES=')) + 1;
const D = new Function(js.slice(a, b) + ';return {SERIES};')();
// SAMA dengan fungsi dalam game (pecahAyat / kunciAyat)
const pecah = t => String(t).replace(/([?!])\.(\s|$)/g, '$1$2').split(/(?<=[.!?])\s+/).map(x => x.trim()).filter(Boolean);
const kunci = t => t.toLowerCase().replace(/[\s"'“”‘’]+/g, ' ').replace(/[\s.!?,:;]+$/, '').trim();
const fnv = t => { let h = 0x811c9dc5; for (const ch of t) { h ^= ch.codePointAt(0); h = Math.imul(h, 0x01000193) >>> 0 } return h.toString(16).padStart(8, '0') };
const map = new Map();
const tambah = t => { for (const seg of pecah(t)) { const k = kunci(seg); if (k && !map.has(fnv(k))) map.set(fnv(k), seg) } };
['A.', 'B.', 'C.', 'Betul!', 'Jom cuba lagi!', 'Selamat kembali, Adik! Jom kita teruskan hari yang baik.',
 'Hai Adik! Sedia untuk hari yang baik?',
 'Hai Adik! Saya Kak Nur. Jom ikut pengembaraan kecil: bangun pagi, sarapan, melintas jalan, beraya di rumah Mei Ling, dan... ada sesuatu yang berlaku di kampung Atuk! Setiap pilihan yang baik, dapat bintang dan pelekat.',
 'Masa bermain hari ini sudah habis, Adik. Jom rehatkan mata, minum air dan bermain di luar. Jumpa esok ya!'].forEach(tambah);
for (const sr of D.SERIES) for (const bb of sr.sc) for (const v of bb.v) {
  tambah(v.q + '.'); tambah(v.ok);
  if (v.c) for (const c of v.c) { tambah(c[0] + '.'); if (c[2]) tambah(c[2]) }
  if (v.hint) tambah(v.hint);
  if (v.s) for (const x of v.s) { tambah(x + '.'); tambah(`Belum lagi "${x}".`) }
  if (v.i) for (const x of v.i) { tambah(x[0] + '.'); tambah(`${x[0]} bukan di situ.`) }
  if (v.b) for (const x of v.b) tambah(x + '.');
}
fs.mkdirSync(outDir, { recursive: true });
const arr = [...map].map(([id, teks]) => ({ id, teks }));
fs.writeFileSync(outDir + '/senarai.json', JSON.stringify(arr, null, 1));
console.log('ayat:', arr.length, 'aksara:', arr.reduce((n, x) => n + x.teks.length, 0));
