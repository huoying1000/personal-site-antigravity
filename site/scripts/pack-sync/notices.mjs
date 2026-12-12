import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

export function publishedAssetNotices(repo) {
  const publicDir = join(repo, 'site/public');
  const study = 'v18/study-blender';
  const glb = study + '/study-desktop.glb';
  const credits = [];
  if (existsSync(join(publicDir, glb))) {
    const source = readFileSync(join(publicDir, study, 'CREDITS.md'), 'utf8');
    credits.push('', 'V18 书房 / Study room');
    for (const [, asset, author, url] of source.matchAll(/^\| ([^|]+?) \| [^|]+ \| ([^|]+?) \| (https:\/\/polyhaven\.com\/a\/[^ |]+) \| CC0 1\.0 \|$/gm)) {
      credits.push(`[CC0-1.0] Poly Haven · ${asset} — ${author} — ${url} — ${glb}`);
    }
    credits.push(`书房烘焙派生：${study}/lm-*.webp、v18/poster/study-*.webp。出处见 ${study}/CREDITS.md。`,
      `[Apache-2.0] Basis Universal v1.50.0 — Binomial LLC — ${study}/basis/basis_transcoder.js、${study}/basis/basis_transcoder.wasm`,
      '运行时文件与 Basis Universal v1_50_0 和 three.js r187（npm three 0.187.0）同名文件字节一致。',
      'https://github.com/BinomialLLC/basis_universal/tree/v1_50_0/webgl/transcoder/build',
      'https://github.com/mrdoob/three.js/tree/r187/examples/jsm/libs/basis',
      '该版本许可正文见本文件的 Basis Universal v1.50.0 许可段。',
      '[MIT] ktx2-encoder 0.6.0 — https://github.com/gz65555/ktx2-encoder — 本机生成 GLB 内 KTX2。运行时使用上列转码器。');
  }

  const curated = 'v18/curated';
  if (existsSync(join(publicDir, curated))) {
    const { prints, textureSelection } = JSON.parse(readFileSync(join(repo, 'tools/curate/registry.json'), 'utf8'));
    const images = readdirSync(join(publicDir, curated, 'prints')).sort();
    const textures = readdirSync(join(publicDir, curated, 'textures')).sort();
    credits.push('', 'V18 馆藏图片和材质 / Museum images and textures');
    for (const { id, artist, date, institution, accession, pageUrl, sourceRights } of prints) {
      const files = images.filter(file => file.startsWith(id + '-'));
      if (!files.length) continue;
      const paths = files.map(file => curated + '/prints/' + file);
      if (id === 'print-rijks-rppao29112') paths.push(glb + '（画框装裱图）');
      if (['print-rijks-rpp1953185', 'print-rijks-rpp19133589'].includes(id)) paths.push('v18/study-c/study-c.glb');
      credits.push(`${artist} · ${date} · ${institution} ${accession} — ${pageUrl} — ${sourceRights} — ${paths.join('、')}`);
    }
    for (const [slot, { id, url, license }] of Object.entries(textureSelection)) {
      if (!textures.some(file => file.startsWith(slot + '-'))) continue;
      const use = slot === 'linen' ? `、书房封面 ${curated}/textures/linen-color-512.webp、${glb} 内窗帘` : '';
      credits.push(`[${license}] ${id} — ${url} — ${curated}/textures/${slot}-*.webp${use}`);
    }
  }
  return credits;
}
