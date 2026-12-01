// Prepara os filmes de boneco palito (stick-film) para a biblioteca: preview mudo 6 s + poster + filme inteiro com som.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
const HERE = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const HOME = process.env.USERPROFILE || 'C:/Users/Pires';
const FILMS = path.join(HOME, 'StickFilms/films');
const CHARS = path.join(HOME, 'StickFilms/characters');
const MED = path.join(HERE, 'media/stick');
const FF = 'D:/Utilitarios/ffmpeg7/bin/ffmpeg.exe';
for (const d of ['', 'posters', 'full', 'chars']) fs.mkdirSync(path.join(MED, d), { recursive: true });

const TITLES = {
  'casa-bagunca': 'Bagunça na Sala',
  'frida-dog': 'Frida Dog',
  'fridoca-luna': 'A Fridoca e a Luna',
  'luna-frida': 'Luna e Frida',
};
const NOTES = {
  'casa-bagunca': 'Dois cachorros contra a casa: a Frida derruba tudo, a Luna acha o saco de ração. 5 falas em PT-BR, 30 s.',
  'frida-dog': 'Apresentação de personagem em 7 s: a Frida se apresenta em uma frase, com fanfarra. Serve como cartão de visita.',
  'fridoca-luna': 'O filme completo: 8 cenas, 4 cenários (sala, cozinha, parque, cidade), 2 min, narração PT-BR e trilha.',
  'luna-frida': 'Dupla em 10 s, com troca de cenário e piada final. O formato mais curto do kit.',
};

const items = [];
for (const slug of Object.keys(TITLES)) {
  const src = path.join(FILMS, slug, 'out', slug + '.mp4');
  if (!fs.existsSync(src)) { console.log('falta ' + slug); continue; }
  const prev = path.join(MED, slug + '.mp4');
  const pos = path.join(MED, 'posters', slug + '.jpg');
  const full = path.join(MED, 'full', slug + '.mp4');
  const dur = Number(execFileSync('D:/Utilitarios/ffmpeg7/bin/ffprobe.exe', ['-v','error','-show_entries','format=duration','-of','csv=p=0',src]).toString().trim());
  if (!fs.existsSync(prev) || fs.statSync(prev).size < 20000) {
    execFileSync(FF, ['-y','-ss','1','-i',src,'-t','6','-vf','scale=480:-2','-r','24','-an','-c:v','libx264','-preset','veryfast','-crf','30','-movflags','+faststart',prev], { stdio: 'ignore' });
  }
  if (!fs.existsSync(pos) || fs.statSync(pos).size < 3000) {
    execFileSync(FF, ['-y','-ss','2','-i',prev,'-frames:v','1','-q:v','4',pos], { stdio: 'ignore' });
  }
  if (!fs.existsSync(full) || fs.statSync(full).size !== fs.statSync(src).size) fs.copyFileSync(src, full);
  const text = JSON.parse(fs.readFileSync(path.join(FILMS, slug, 'script.json'), 'utf8'));
  items.push({
    slug, id: 'stick-' + slug, kind: 'film', title: TITLES[slug], note: NOTES[slug],
    dur: Math.round(dur), voice: text.voice || '',
    lines: (text.paragraphs || []).map(p => p.text),
    video: fs.existsSync(prev) ? 'media/stick/' + slug + '.mp4' : null,
    full: fs.existsSync(full) ? 'media/stick/full/' + slug + '.mp4' : null,
    poster: fs.existsSync(pos) ? 'media/stick/posters/' + slug + '.jpg' : null,
    w: 480, h: 270,
  });
}

// Quatro estilos desenhados pelo motor (linha, silhueta, esboço, chapado).
const stylesSrc = path.join(HOME, 'StickFilms/styles.png');
const stylesOut = path.join(MED, 'chars', 'estilos.jpg');
if (fs.existsSync(stylesSrc) && !fs.existsSync(stylesOut)) {
  execFileSync(FF, ['-y','-i',stylesSrc,'-vf','scale=1200:-2','-q:v','4',stylesOut], { stdio: 'ignore' });
}
if (fs.existsSync(stylesOut)) items.push({ slug: 'estilos', id: 'stick-estilos', kind: 'look', title: 'Os 4 estilos que o motor desenha', note: 'Linha, silhueta, esboço e chapado: o mesmo rig, quatro acabamentos. O estilo escolhido vale para o filme inteiro.', lines: [], video: null, full: null, poster: 'media/stick/chars/estilos.jpg', w: 1200, h: 675 });

// Personagem: a imagem-mestra em que o rig é medido.
const charFrom = path.join(CHARS, 'fridoca', 'kit', '01-master.jpg');
const charOut = path.join(MED, 'chars', 'fridoca.jpg');
if (fs.existsSync(charFrom)) {
  if (!fs.existsSync(charOut)) execFileSync(FF, ['-y','-i',charFrom,'-vf','scale=900:-2','-q:v','5',charOut], { stdio: 'ignore' });
  items.push({ slug: 'fridoca', id: 'stick-char-fridoca', kind: 'char', title: 'Fridoca', note: 'Bulldog chique de colar de pérolas: a imagem-mestra em que o rig é medido. As poses (31 linhas) saem de uma folha separada e o motor interpola entre elas.', lines: [], video: null, full: null, poster: 'media/stick/chars/fridoca.jpg', w: 900, h: 900 });
}

// O ponto do estilo: palito 2D dentro de cena com profundidade. 2x2 de quadros dos próprios filmes.
const stills = [
  ['casa-bagunca', '9'],
  ['fridoca-luna', '32'],
  ['fridoca-luna', '64'],
  ['fridoca-luna', '104'],
];
const sceneOut = path.join(MED, 'chars', 'cenas.jpg');
const stillPaths = [];
for (const [slug, t] of stills) {
  const src = path.join(FILMS, slug, 'out', slug + '.mp4');
  const dst = path.join(MED, 'chars', 'still-' + slug + '-' + t + '.jpg');
  if (!fs.existsSync(src)) continue;
  if (!fs.existsSync(dst)) execFileSync(FF, ['-y', '-ss', t, '-i', src, '-frames:v', '1', '-vf', 'scale=640:-2', '-q:v', '4', dst], { stdio: 'ignore' });
  stillPaths.push(dst);
}
if (stillPaths.length === 4) {
  if (!fs.existsSync(sceneOut)) {
    execFileSync(FF, ['-y', '-i', stillPaths[0], '-i', stillPaths[1], '-i', stillPaths[2], '-i', stillPaths[3], '-filter_complex',
      '[0:v]scale=640:360:force_original_aspect_ratio=increase,crop=640:360[a];[1:v]scale=640:360:force_original_aspect_ratio=increase,crop=640:360[b];[2:v]scale=640:360:force_original_aspect_ratio=increase,crop=640:360[c];[3:v]scale=640:360:force_original_aspect_ratio=increase,crop=640:360[d];[a][b]hstack[t];[c][d]hstack[u];[t][u]vstack', '-q:v', '4', sceneOut], { stdio: 'ignore' });
  }
  for (const p of stillPaths) fs.rmSync(p, { force: true });
  items.push({ slug: 'cenas', id: 'stick-cenas', kind: 'scene', title: 'Palito 2D em cena 3D', note: 'O personagem é desenhado em 2D (linha, silhueta, esboço ou chapado), mas entra num cenário com perspectiva, câmera que anda e sombra no chão: sala, cozinha, parque e cidade. O resultado lê como 3D sem perder o traço de boneco palito.', lines: [], video: null, full: null, poster: 'media/stick/chars/cenas.jpg', w: 1280, h: 720 });
}

fs.writeFileSync(path.join(HERE, 'stick.json'), JSON.stringify(items, null, 1));
console.log('stick.json: ' + items.length + ' itens (' + items.filter(i=>i.kind==='film').length + ' filmes)');