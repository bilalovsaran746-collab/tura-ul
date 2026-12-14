// Собирает папку www для приложения: файлы сайта + шрифты внутри (работает без интернета).
import { rmSync, mkdirSync, cpSync, existsSync, readFileSync, writeFileSync, readdirSync } from 'node:fs';
rmSync('www', { recursive: true, force: true });
mkdirSync('www/fonts', { recursive: true });
for (const f of ['index.html', 'manifest.webmanifest', 'icon.svg', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'quran.json']) {
  if (existsSync(f)) cpSync(f, `www/${f}`);
}
// Локальные шрифты вместо Google Fonts
const faces = [];
const take = (pkg, family, weight) => {
  const css = readFileSync(`node_modules/@fontsource/${pkg}/${weight}.css`, 'utf8');
  for (const m of css.matchAll(/@font-face\s*\{([\s\S]*?)\}/g)) {
    const file = (m[1].match(/files\/([\w-]+\.woff2)/) || [])[1];
    if (!file || !/-(cyrillic|cyrillic-ext|latin)-\d+-normal\.woff2$/.test(file)) continue;
    const range = (m[1].match(/unicode-range:\s*([^;]+);/) || [])[1];
    cpSync(`node_modules/@fontsource/${pkg}/files/${file}`, `www/fonts/${file}`);
    faces.push(`@font-face{font-family:'${family}';font-style:normal;font-display:swap;font-weight:${weight};src:url(fonts/${file}) format('woff2');unicode-range:${range}}`);
  }
};
take('prata', 'Prata', 400);
for (const w of [400, 500, 600, 700]) take('golos-text', 'Golos Text', w);
let html = readFileSync('www/index.html', 'utf8');
html = html.replace(/<link rel="?preconnect"?[^>]*fonts\.googleapis\.com"?>/, '')
  .replace(/<link rel="?preconnect"?[^>]*fonts\.gstatic\.com"?[^>]*>/, '')
  .replace(/<link href="?https:\/\/fonts\.googleapis\.com\/css2[^>]*>/, `<style>${faces.join('')}</style>`);
writeFileSync('www/index.html', html);
console.log(`www готова, шрифтов: ${readdirSync('www/fonts').length}`);
