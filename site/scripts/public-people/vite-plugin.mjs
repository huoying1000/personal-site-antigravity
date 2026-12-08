import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
import { readFileSync } from 'node:fs';
import { filterAndScan } from './build.mjs';
import { verifyApprovals } from './exempt.mjs';

// Runs after Vite has copied public/ into dist/: replaces the private people files with the whitelisted public ones,
// then scans every file in dist for fragments of the private text. The build rejects totals above the configured ceiling.
export function publicPeople({ maxHits = 0 } = {}) {
  if (!Number.isSafeInteger(maxHits) || maxHits < 0) throw new Error('[public-people] invalid scan baseline');
  let outDir;
  let root;
  return {
    name: 'public-people-filter',
    apply: 'build',
    configResolved(config) { root = config.root; outDir = resolve(config.root, config.build.outDir); },
    closeBundle: {
      order: 'post',
      handler() {
        const unverified = verifyApprovals(siteRoot, path => readFileSync(path, 'utf8'));
        if (unverified.length) throw new Error('[public-people] author-approved sentence not found in its cited author content: ' + unverified.join(', '));
        const src = resolve(root, 'public/people');
        const { written, scan } = filterAndScan(src, outDir);
        const summary = `[public-people] ${written.people} people, keys ok=${written.keysOk}, circle lines=${written.relations.circle}, ` +
          `scanned ${scan.scanned} files against ${scan.lexiconSize}+${scan.englishSize} fragments, hits=${scan.totalHits} ` +
          `(han ${scan.legacyHits}, en-letters ${scan.letterHits}, en-words ${scan.wordHits}), limit=${maxHits}`;
        if (!written.keysOk) throw new Error(summary + ' | invalid public people keys; build failed');
        if (scan.totalHits > maxHits) {
          const where = scan.files.slice(0, 12).map(file => `${file.file}:${file.hits}`).join(', ');
          throw new Error(summary + (where ? ' | files: ' + where : '') + ' | private fragments found in public output; build failed');
        }
        console.log(summary);
      },
    },
  };
}

// The author content the approvals cite lives in this repo's site/, whichever project root Vite runs in (the test fixtures too).
const siteRoot = fileURLToPath(new URL('../../', import.meta.url)).replace(/[\/]$/u, '');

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
