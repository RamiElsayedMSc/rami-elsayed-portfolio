import { copyFile, mkdir, readFile, writeFile } from 'node:fs/promises';

const source = new URL('./src/', import.meta.url);
const output = new URL('./dist/', import.meta.url);
const read = (path) => readFile(new URL(path, source), 'utf8');

const template = await read('index.html');
const markers = [...template.matchAll(/^([ \t]*)<!-- component: ([a-z-]+) -->$/gm)];
let page = template;

for (const [marker, indent, name] of markers) {
  const component = await read(`components/${name}.html`);
  const lines = component.trimEnd().split('\n');
  const markup = lines.map((line) => (line ? indent + line : '')).join('\n');
  page = page.replace(marker, () => markup);
}

const styles = await Promise.all(['base', 'navigation', 'intro', 'experience'].map(
  (name) => read(`styles/${name}.css`)
));

await Promise.all([
  mkdir(new URL('css/', output), { recursive: true }),
  mkdir(new URL('assets/documents/', output), { recursive: true }),
]);

const cv = 'assets/documents/Rami_Elsayed_CV.pdf';
await Promise.all([
  writeFile(new URL('index.html', output), page),
  writeFile(new URL('css/styles.css', output), styles.join('\n')),
  copyFile(new URL(cv, source), new URL(cv, output)),
]);
