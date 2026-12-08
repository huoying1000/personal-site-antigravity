import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
import { filterAndScan } from './build.mjs';

// Runs after Vite has copied public/ into dist/: replaces the private people files with the whitelisted public ones,
// then scans every file in dist for fragments of the private text. Any hit fails the build.
export function publicPeople() {
  let outDir;
  let root;
  return {
    name: 'public-people-filter',
    apply: 'build',
    configResolved(config) { root = config.root; outDir = resolve(config.root, config.build.outDir); },
    closeBundle: {
      order: 'post',
      handler() {
        const src = resolve(root, 'public/people');
        const { written, scan } = filterAndScan(src, outDir);
        const summary = `[public-people] ${written.people} people, keys ok=${written.keysOk}, circle lines=${written.relations.circle}, ` +
          `scanned ${scan.scanned} files against ${scan.lexiconSize}+${scan.englishSize} fragments, hits=${scan.totalHits} ` +
          `(han ${scan.legacyHits}, en-letters ${scan.letterHits}, en-words ${scan.wordHits})`;
        if (!written.keysOk || scan.totalHits) {
          const where = scan.files.slice(0, 12).map(file => `${file.file}:${file.hits}`).join(', ');
          throw new Error(summary + (where ? ' | files: ' + where : '') + ' | private fragments found in public output; build failed');
        }
        console.log(summary);
      },
    },
  };
}

export const defaultPeopleDir = fileURLToPath(new URL('../../public/people', import.meta.url));

// Build projection of a non-people public input: the bundle imports a copy of the (protected, untouched) public-ties graph
// without event nodes or event edges, and with person nodes cut down to alias-derived structure.
import { projectTies, tiesProblems } from './ties-projection.mjs';

export function publicProjection() {
  return {
    name: 'public-projection',
    enforce: 'pre',
    transform(code, id) {
      if (!/[\\/]a31-public-ties\.json$/u.test(id.split('?')[0])) return null;
      const projected = projectTies(JSON.parse(code));
      const problems = tiesProblems(projected);
      if (problems.length) throw new Error('[public-projection] ties projection failed: ' + problems.join(','));
      return { code: JSON.stringify(projected), map: null };
    },
  };
}
