import sharp from 'sharp';
import { basename, extname } from 'node:path';

export const widths = [480, 960, 1600];
const maxImageBytes = 350_000;
const sourceOptions = { limitInputPixels: 50_000_000 };
const qualitySteps = [82, 79, 76, 73, 70];

function mainColor(pixels) {
  const points = [];
  for (let i = 0; i < pixels.length; i += 3) points.push([...pixels.subarray(i, i + 3)]);
  let seed = 18;
  const random = () => {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 2 ** 32;
  };
  const distance = (p, c) => (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2;
  let centers = [points[Math.floor(random() * points.length)]];
  while (centers.length < 5) {
    const weights = points.map(p => Math.min(...centers.map(c => distance(p, c))));
    let draw = random() * weights.reduce((sum, weight) => sum + weight, 0);
    const index = weights.findIndex(weight => (draw -= weight) < 0);
    centers.push(points[index < 0 ? 0 : index]);
  }
  let bins;
  for (let round = 0; round < 20; round++) {
    bins = centers.map(() => ({ sum: [0, 0, 0], count: 0 }));
    for (const p of points) {
      const d = centers.map(c => distance(p, c));
      const bin = bins[d.indexOf(Math.min(...d))];
      bin.count++;
      p.forEach((value, channel) => { bin.sum[channel] += value; });
    }
    const next = centers.map((c, i) => bins[i].count ? bins[i].sum.map(n => n / bins[i].count) : c);
    const stable = next.every((c, i) => distance(c, centers[i]) === 0);
    centers = next;
    if (stable) break;
  }
  const largest = bins.reduce((best, bin, i) => bin.count > bins[best].count ? i : best, 0);
  return '#' + centers[largest].map(n => Math.round(n).toString(16).padStart(2, '0')).join('');
}

export function imagePath(id, name) {
  return 'img/' + id + '/' + basename(name, extname(name));
}

export async function deriveImage(bytes) {
  if (bytes.length > 40_000_000) throw new Error('源图超出 40 MB');
  const source = sharp(bytes, sourceOptions).autoOrient().toColourspace('srgb');
  const { autoOrient: { width } } = await source.metadata();
  if (width < 960) throw new Error('图片太小，源图宽须达到 960 px');

  const encode = (w, q) => source.clone().resize({ width: w, withoutEnlargement: true })
    .webp({ quality: q, effort: 5 }).toBuffer({ resolveWithObject: true });
  let largest, q;
  for (q of qualitySteps) {
    largest = await encode(1600, q);
    if (largest.data.length <= maxImageBytes) break;
  }
  if (largest.data.length > maxImageBytes) throw new Error('1600 WebP 在质量 70 时仍有 ' + largest.data.length + ' B');

  const [small, medium, sample] = await Promise.all([
    encode(480, q),
    encode(960, q),
    source.clone().resize(64, 64, { fit: 'inside', kernel: 'nearest' }).removeAlpha().raw().toBuffer(),
  ]);
  let lqip;
  for (const quality of [50, 35, 20, 1]) {
    const preview = await source.clone().resize(16, 16, { fit: 'fill' }).webp({ quality, effort: 5 }).toBuffer();
    lqip = 'data:image/webp;base64,' + preview.toString('base64');
    if (lqip.length <= 600) break;
  }
  if (lqip.length > 600) throw new Error('16×16 LQIP 超出 600 B');
  return {
    w: largest.info.width, h: largest.info.height, dominant: mainColor(sample), lqip, q,
    outputs: [small.data, medium.data, largest.data],
  };
}
