// node qa/i18n.mjs — every Russian phrase in the sources must turn into English without leftovers
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const H = path.dirname(fileURLToPath(import.meta.url)), html = fs.readFileSync(path.join(H, '../../index.html'), 'utf8');
const gl = html.match(/const GL=`([\s\S]*?)`;/)[1].split('\n').map(l => l.split('|')); const bad = gl.filter(l => l.length !== 3 || l.some(x => !x)); if (bad.length) console.log('bad glossary lines', bad);
const GM = Object.fromEntries(gl.map(l => [l[0], l[2]])), rx = new RegExp('(^|[^\\p{L}])(' + Object.keys(GM).sort((a, b) => b.length - a.length).map(s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')(?![\\p{L}])', 'gu');
let js = html.slice(html.indexOf('const PHOTO=')).replace(/const GL=`[\s\S]*?`;/, '').replace(/const LEGAL=\{[\s\S]*?\n\};/, '').replace(/const CATALOG=.*?\n/, '').replace(/\/\*[\s\S]*?\*\//g, '');
const out = new Set(); for (const m of js.matchAll(/[^<>`'"{}$\n]*[А-Яа-яЁё][^<>`'"{}$\n]*/g)) { const t = m[0].trim(), v = t.replace(rx, (a, p, k) => p + GM[k]); if (/[А-Яа-яЁё]/.test(v)) out.add(t + '   =>   ' + v) }
console.log([...out].join('\n')); console.log(out.size + ' untranslated');
