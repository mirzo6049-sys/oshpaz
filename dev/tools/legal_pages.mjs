// privacy.html and terms.html from the same LEGAL texts as the app (run after the site is built)
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), '../..'), html = fs.readFileSync(path.join(R, 'index.html'), 'utf8');
const LEGAL = new Function(html.match(/const LEGAL=\{[\s\S]*?\n\};/)[0] + 'return LEGAL')(), e = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const N = { ru: 'Русский', tg: 'Тоҷикӣ', en: 'English' };
for (const k of ['privacy', 'terms']) { const f = path.join(R, k + '.html'); let p = fs.readFileSync(f, 'utf8'); const i = p.indexOf('<section lang="ru">'), j = p.lastIndexOf('</section>') + 10;
  const body = ['ru', 'tg', 'en'].map(l => `<section lang="${l}"><h2>${e(LEGAL[k][l][0])} · ${N[l]}</h2>${LEGAL[k][l].slice(1).map(x => `<p>${e(x)}</p>`).join('')}</section>`).join('');
  if (p.slice(i, j) !== body) p = (p.slice(0, i) + body + p.slice(j)).replace(/(Updated: )\d{4}-\d\d-\d\d/, '$1' + new Date().toISOString().slice(0, 10)); fs.writeFileSync(f, p) }
