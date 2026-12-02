export const SPACES = [
  { id: 'now', index: '01', name: '此刻', note: '正在探索的方向与最近的经历。', context: [], stories: ['P112', 'P110'], missing: '最近一次更新和眼下的变化，待本人补充。' },
  { id: 'interest', index: '02', name: '兴趣', note: '把“曾经、变了、还只是愿望”分开摆放。', context: [], stories: ['P105', 'P106', 'P107', 'P108'], missing: '现在最愿意花时间的三件事，待本人补充。' },
  { id: 'thought', index: '03', name: '思想', note: '问题、当时的想法，以及还空着的后记。', context: [], stories: ['P111', 'P104'], missing: '后记和现在的判断，待本人补充。' },
  { id: 'make', index: '04', name: '动手', note: '做过的尝试与过程；不把设想说成已交付。', context: [], stories: ['P101', 'P102', 'P103', 'P104'], missing: '失败与复盘的细节，待本人补充。' },
  { id: 'together', index: '05', name: '一起走过', note: '人与人之间的交流，留下了一些片段。', context: [], stories: ['P109', 'P110'], missing: '更多相遇和共同经历，慢慢补上。' },
  { id: 'unfinished', index: '06', name: '未完待续', note: '愿望与停下的地方；不把旧愿望升级成现在的承诺。', context: [], stories: ['P106', 'P108', 'P112'], missing: '哪些仍在继续、哪些已经放下，待本人补充。' },
];

export function spaceHash(id) {
  if (!id) return '#spaces';
  const found = SPACES.find(item => item.id === id);
  return found ? `#space=${encodeURIComponent(found.name)}` : '#spaces';
}

export function readSpaceHash() {
  const raw = location.hash.replace(/^#/, '');
  if (!raw) return null;
  if (raw === 'spaces') return { kind: 'overview', id: null };
  if (raw === 'people') return { kind: 'space', id: 'together' };
  const name = new URLSearchParams(raw).get('space');
  const found = SPACES.find(item => item.name === name || item.id === name);
  return found ? { kind: 'space', id: found.id } : null;
}

