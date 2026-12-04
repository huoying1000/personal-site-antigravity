import * as T from 'three';

const radians = T.MathUtils.degToRad;
const clamp = T.MathUtils.clamp;
const PREVIEW_DEGREES = 11;

function spring() {
  let position = 0, velocity = 0;
  return {
    get value() { return position; },
    reset() { position = velocity = 0; },
    step(target, elapsed) {
      const steps = Math.max(1, Math.ceil(elapsed * 120));
      const dt = elapsed / steps;
      for (let i = 0; i < steps; i++) {
        velocity += (180 * (target - position) - 22 * velocity) * dt;
        position += velocity * dt;
      }
      if (Math.abs(position - target) < .015 && Math.abs(velocity) < .12) {
        position = target;
        velocity = 0;
      }
      return position !== target || velocity !== 0;
    },
  };
}

export function paperPreview() {
  const fold = spring(), ribbon = spring();
  let previous, pointer, impulse = 0, ribbonAngle = 0;
  return {
    movePointer(x, now) {
      if (pointer) {
        const elapsed = Math.max(12, now - pointer.now);
        impulse = clamp((x - pointer.x) * 180 / elapsed, -1.65, 1.65);
      }
      pointer = {x, now};
    },
    leavePointer() { pointer = undefined; },
    reset() {
      fold.reset();
      ribbon.reset();
      previous = pointer = undefined;
      impulse = ribbonAngle = 0;
    },
    get fold() { return clamp(fold.value, 0, 12); },
    get ribbon() { return ribbonAngle; },
    step(now, preview, wind) {
      const elapsed = previous === undefined ? 1/60 : clamp((now - previous) / 1000, 0, .05);
      previous = now;
      impulse *= Math.exp(-elapsed * 8);
      if (Math.abs(impulse) < .015) impulse = 0;
      const folding = fold.step(preview ? PREVIEW_DEGREES : 0, elapsed);
      const swaying = ribbon.step(impulse, elapsed);
      const breeze = wind === null ? 0 : .22 * Math.sin(wind * 2.1);
      ribbonAngle = clamp(ribbon.value + breeze, -1.8, 1.8);
      if (!folding && !swaying && impulse === 0) previous = undefined;
      return folding || swaying || impulse !== 0;
    },
  };
}

export function bindPaperMotion(nodes, hinge, popup) {
  const axis = new T.Vector3(1, 0, 0);
  const rotation = new T.Quaternion();
  const layers = popup.layers.map(({node,restDeg,openDeg}) => ({
    mesh: nodes.get(node), rest: restDeg, range: openDeg-restDeg,
  }));
  if (layers.some(({mesh}) => !mesh)) throw Error('立体纸艺缺少折轴节点');
  const feet = hinge.children.filter(mesh => mesh.morphTargetDictionary?.[popup.feetMorph] !== undefined);
  const ribbons = ['Primary','Secondary'].map((name, index) => {
    const mesh = nodes.get('Ribbon_Bookmark_' + name);
    const position = mesh.geometry.getAttribute('position');
    const rest = position.array.slice();
    let root = Infinity, tip = -Infinity;
    for (let i = 2; i < rest.length; i += 3) {
      root = Math.min(root, rest[i]);
      tip = Math.max(tip, rest[i]);
    }
    return {mesh, position, rest, root, span: tip-root, gain: index === 0 ? 1 : -.72};
  });
  return (degrees, sway) => {
    const raised = clamp(degrees/popup.maxHingeDeg, 0, 1);
    for (const {mesh,rest,range} of layers) {
      mesh.quaternion.copy(rotation.setFromAxisAngle(axis, radians(rest+range*raised)));
    }
    for (const mesh of feet) mesh.morphTargetInfluences[mesh.morphTargetDictionary[popup.feetMorph]] = raised;
    for (const {mesh,position,rest,root,span,gain} of ribbons) {
      const angle = radians(sway*gain);
      for (let i = 0; i < position.count; i++) {
        const j = i*3;
        const offset = rest[j+2]-root;
        const bend = angle*offset/span;
        position.setXYZ(i, rest[j]+offset*Math.sin(bend), rest[j+1], root+offset*Math.cos(bend));
      }
      position.needsUpdate = true;
      mesh.geometry.computeVertexNormals();
    }
  };
}

export function filament() {
  let current = 0, from = 0, target = 0, started = null, firstFrame = false;
  return {
    sample(now, requested, instant = false) {
      if (instant) {
        from = target = current = requested;
        started = null;
        firstFrame = false;
      } else if (requested !== target) {
        from = current;
        target = requested;
        started = now;
        firstFrame = true;
      }
      const progress = started === null ? 1 : clamp((now-started)/320,0,1);
      const heat = progress*progress*(3-2*progress);
      current = T.MathUtils.lerp(from,target,heat);
      // Chromaticity leads the luminous output as a tungsten filament heats.
      const warm = target > from ? 1-(1-progress)**2 : 1;
      return {weight:current, warm, progress, moving:progress<1};
    },
    firstFrameDrawn(now) {
      if (!firstFrame) return;
      firstFrame = false;
      started = now;
    },
  };
}
