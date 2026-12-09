// Иконки, заставка, значок уведомлений и номер версии для Android-проекта.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { execSync } from 'node:child_process';
const res = 'android/app/src/main/res';
execSync('python3 scripts/make-res.py', { stdio: 'inherit' });

const n = parseInt(process.env.BUILD_NUMBER || '1', 10);
const gradle = 'android/app/build.gradle';
let g = readFileSync(gradle, 'utf8');
g = g.replace(/versionCode\s+\d+/, `versionCode ${n}`).replace(/versionName\s+"[^"]*"/, `versionName "1.0.${n}"`);
writeFileSync(gradle, g);

const manifest = 'android/app/src/main/AndroidManifest.xml';
let m = readFileSync(manifest, 'utf8');
for (const p of ['android.permission.POST_NOTIFICATIONS', 'android.permission.SCHEDULE_EXACT_ALARM', 'android.permission.RECEIVE_BOOT_COMPLETED', 'android.permission.ACCESS_COARSE_LOCATION', 'android.permission.ACCESS_FINE_LOCATION']) {
  if (!m.includes(p)) m = m.replace('</manifest>', `    <uses-permission android:name="${p}" />\n</manifest>`);
}
writeFileSync(manifest, m);

const colors = `${res}/values/colors.xml`;
if (existsSync(colors)) {
  let c = readFileSync(colors, 'utf8');
  c = c.replace(/(<color name="colorPrimary">)[^<]*/, '$1#0C1424').replace(/(<color name="colorPrimaryDark">)[^<]*/, '$1#0C1424').replace(/(<color name="colorAccent">)[^<]*/, '$1#E8B85E');
  writeFileSync(colors, c);
}
console.log(`android готов: версия 1.0.${n}`);
