// D1 provenance: outputs/D1/lab/lighting-presets.mjs
export const daylight = [
  {
    id: 'late_night', minute: 90, time: '01:30', label: '凌晨',
    backdrop: '#221f24',
    window: { position: [-1.79, .60, .78], color: '#a5c9ed', intensity: .14 },
    ambient: { sky: '#aebdd8', ground: '#80716e', intensity: .79 },
    lamp: { color: '#ffb770', intensity: .26 },
  },
  {
    id: 'predawn', minute: 315, time: '05:15', label: '黎明',
    backdrop: '#555e73',
    window: { position: [-1.84, .55, .84], color: '#ccd9ff', intensity: .67 },
    ambient: { sky: '#c3d3eb', ground: '#897e85', intensity: 1.15 },
    lamp: { color: '#ffcc8b', intensity: .118 },
  },
  {
    id: 'morning', minute: 450, time: '07:30', label: '清晨',
    backdrop: '#cdd4d9',
    window: { position: [-1.79, .63, .87], color: '#e6efff', intensity: 1.36 },
    ambient: { sky: '#dce8f9', ground: '#b8a38e', intensity: 1.47 },
    lamp: { color: '#ffcc8b', intensity: .032 },
  },
  {
    id: 'noon', minute: 720, time: '12:00', label: '正午',
    backdrop: '#e5dfd1',
    window: { position: [-.79, 3.12, .71], color: '#fff9ee', intensity: 2.34 },
    ambient: { sky: '#fbfcff', ground: '#c2b49f', intensity: 2.13 },
    lamp: { color: '#ffcc8b', intensity: 0 },
  },
  {
    id: 'afternoon', minute: 930, time: '15:30', label: '下午',
    backdrop: '#dfd1b9',
    window: { position: [-1.52, 1.12, 1.06], color: '#fff4e6', intensity: 2.12 },
    ambient: { sky: '#fffaf2', ground: '#c1ad94', intensity: 2.01 },
    lamp: { color: '#ffcc8b', intensity: 0 },
  },
  {
    id: 'dusk', minute: 1095, time: '18:15', label: '黄昏',
    backdrop: '#a68a7b',
    window: { position: [-1.97, .47, .58], color: '#ffd8a4', intensity: .99 },
    ambient: { sky: '#e4d6dc', ground: '#9a7770', intensity: 1.10 },
    lamp: { color: '#ffcc8b', intensity: .18 },
  },
  {
    id: 'night', minute: 1290, time: '21:30', label: '晚上',
    backdrop: '#333941',
    window: { position: [-1.79, .60, .78], color: '#b1c9ff', intensity: .24 },
    ambient: { sky: '#cad7f1', ground: '#968c9e', intensity: 1.02 },
    lamp: { color: '#ffcc8b', intensity: .42 },
  },
];

export const lampFixture = {
  base: [.469, .32, .087], source: [.504, .446, .088], target: [.240, .288, .026],
  angle: .67, penumbra: .75, decay: 2, distance: 1.65,
};
