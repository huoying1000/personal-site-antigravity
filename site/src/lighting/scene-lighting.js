import { Color, DirectionalLight, LinearSRGBColorSpace, MathUtils, SpotLight, Vector3 } from 'three';
import { lampFixture } from './lighting-presets.js';
import { lightingStore } from './lighting-store.js';


const roomProfile={
  windowBias:[-1.48,.235,.10], windowGain:1.15, ambientGain:.68,
  source:[.504,.438,.088], target:[.383,.319,.143], gain:3.8, angle:.70,
  cool:[-.64,.50,.49], coolPower:.07, dark:'#313f50', day:'#cfc5b4',
};
// Atelier skylight, warm window and practical share the site's seven clock anchors.
const roomGrades = {
  predawn:[1.05,1,0], morning:[1.73,1.23,0], noon:[1.54,1.15,0],
  afternoon:[1.62,1.32,0], dusk:[1.15,1.12,1], night:[1,1,0], late_night:[.86,1,0],
};
const roomWindow = new Vector3(-1.42,.83,-.24).normalize();
const mapProfile={
  windowBias:[-1.40,1.05,.54], windowGain:1.16, ambientGain:.91,
  source:[-.98,.89,-.59],target:[.27,.045,.12],gain:1.16,angle:1.08,penumbra:.93,
  cool:[1.35,.72,1.05],coolPower:.145,dark:'#252e34',day:'#cec4b2',
};
// Sky, reflected wood, window, sky/window power, practical fraction, moon rim.
const mapGrades={
  predawn:    ['#bccde0','#746259','#adc2da',1.05,.72,.28,.18],
  morning:    ['#f0f4f4','#c6bfb3','#fff1db',1.95,1.62,0,.12],
  noon:       ['#f4f6f5','#d0c9bd','#fff9ee',2.18,1.95,0,.10],
  afternoon:  ['#eef3f4','#c1bbae','#fff1dc',1.94,1.88,0,.15],
  dusk:       ['#c6b3a8','#8e7361','#ffb578',1.02,1.31,.50,.16],
  night:      ['#ac9180','#605045','#a3bbcd',.43,.13,1,.26],
  late_night: ['#a18677','#51443c','#8caabe',.42,.12,.62,.18],
};
const galleryWindow=new Vector3(-1.32,1.42,-.58).normalize();
const study={room:roomProfile,map:mapProfile};

const roomLampDistance = Math.hypot(...lampFixture.source.map((value, i) => value - lampFixture.target[i]));

// Keep each scene's shadow bounds and aim. Map the common light to its scene scale.
const fixtures = {
  book: { windowDistance: Math.hypot(.59, .66, .45), source: [.17, .225, .125], target: [.068, .008, -.046],
    gain: .71, angle: .60, penumbra: .84, desktopShadow: 1024 },
  room: { windowDistance: Math.hypot(1.26, 1.56, .91), source: lampFixture.source, target: lampFixture.target,
    gain: 1, angle: lampFixture.angle, penumbra: lampFixture.penumbra, desktopShadow: 2048 },
  map: { windowDistance: Math.hypot(1.7, 3.4, 1.1), source: [.75, .63, .41], target: [.22, .070, .06],
    gain: .82, angle: .62, penumbra: .80, desktopShadow: 2048 },
};

export function shadowWeights(sharedLamp) {
  return {
    window: 1 - MathUtils.smoothstep(sharedLamp, .08, .16),
    lamp: MathUtils.smoothstep(sharedLamp, .16, .26),
  };
}

function setColor(color, components) {
  color.setRGB(...components, LinearSRGBColorSpace);
}

export function connectSceneLighting({ kind, scene, sky, windowLight, canvas, invalidate, onLamp }) {
  const isRoom = kind === 'room';
  const profile=study[kind];
  const fixture={...fixtures[kind],...profile};
  const coldRim=profile?new DirectionalLight():null;
  const bias=profile?new Vector3(...profile.windowBias).normalize():null;
  const day=profile?new Color(profile.day):null;
  const dark=profile?new Color(profile.dark):null;
  const tint=new Color();
  if(profile){
    coldRim.position.fromArray(profile.cool);
    scene.add(coldRim);
  }
  const backdropColor = new Color();
  if (kind !== 'book') scene.background = backdropColor;
  const lamp = new SpotLight();
  lamp.position.fromArray(fixture.source);
  lamp.target.position.fromArray(fixture.target);
  const scale = lamp.position.distanceTo(lamp.target.position) / roomLampDistance;
  lamp.angle = fixture.angle;
  lamp.penumbra = fixture.penumbra;
  lamp.decay = lampFixture.decay;
  lamp.distance = lampFixture.distance * scale;
  lamp.shadow.camera.near = .035 * scale;
  lamp.shadow.normalBias = .0013 * scale;
  lamp.shadow.bias = -.00024;
  scene.add(lamp, lamp.target, windowLight.target);

  let applied;
  let roomAmbient = 0;
  let compact;
  let qualityDirty = true;
  const unsubscribe = lightingStore.subscribe(invalidate);

  function fit() {
    const next = document.documentElement.clientWidth <= 600;
    if (compact !== next) {
      compact = next;
      qualityDirty = true;
      invalidate();
    }
    let low = false;
    try { low = localStorage.getItem('v12:desk-quality:1') === 'low'; } catch {}
    const cap = low ? 1 : 2;
    return Math.min(window.devicePixelRatio || 1, cap);
  }

  function tuneShadow(light, strength, pixels, radius) {
    light.castShadow = strength > 0;
    light.shadow.intensity = strength;
    if (light.shadow.map && (!light.castShadow || light.shadow.map.width !== pixels)) {
      light.shadow.dispose();
      light.shadow.map = null;
      light.shadow.mapPass = null;
    }
    light.shadow.mapSize.set(pixels, pixels);
    light.shadow.radius = radius;
  }

  function apply() {
    const next = lightingStore.getSnapshot();
    if (next === applied && !qualityDirty) return false;
    applied = next;
    qualityDirty = false;
    const { backdrop, window, ambient, lamp: source } = next.light;
    setColor(backdropColor, backdrop);
    setColor(windowLight.color, window.color);
    windowLight.position.fromArray(window.position).normalize().multiplyScalar(fixture.windowDistance);
    windowLight.intensity = window.intensity;
    setColor(sky.color, ambient.sky);
    setColor(sky.groundColor, ambient.ground);
    sky.intensity = ambient.intensity;
    setColor(lamp.color, source.color);
    lamp.intensity = source.intensity * scale ** lamp.decay * fixture.gain;
    onLamp?.(source.intensity);
    let night=0;
    if(profile){
      night=MathUtils.smoothstep(source.intensity,.025,.40);
      backdropColor.lerp(tint.copy(day).lerp(dark,night),.62);
      windowLight.position.normalize().lerp(bias,(isRoom ? .94 : .36)*(1-night)).normalize().multiplyScalar(fixture.windowDistance);
      windowLight.intensity*=profile.windowGain;
      sky.intensity*=profile.ambientGain*(1-.09*night);
      setColor(coldRim.color,next.light.ambient.sky);
      coldRim.intensity=profile.coolPower*night;
      if (isRoom) {
        backdropColor.lerp(dark, night * .90);
        windowLight.intensity *= MathUtils.lerp(1, .10, night);
        sky.intensity *= MathUtils.lerp(1, .31, night);
        coldRim.color.set('#a8c6eb');
        coldRim.intensity += .19 * (1-night);
        lamp.color.lerp(tint.set('#ffae66'), night);
        const {first,second,mix}=next.gallery;
        const from=roomGrades[first],to=roomGrades[second];
        const bounce=MathUtils.lerp(from[0],to[0],mix);
        const warmSun=MathUtils.lerp(from[1],to[1],mix);
        const sunset=MathUtils.lerp(from[2],to[2],mix);
        sky.intensity*=bounce;
        windowLight.intensity*=warmSun;
        windowLight.position.normalize().lerp(roomWindow, .89*(1-night)).normalize().multiplyScalar(fixture.windowDistance);
        windowLight.color.lerp(tint.set('#ffb875'),sunset);
        // 3100 K sunset swatch; the practical reaches half the 21:30 reference power.
        lamp.intensity+=sunset*(.42*.5-.18)*scale**lamp.decay*fixture.gain;
        roomAmbient = sky.intensity;
      } else if (kind === 'map') {
        const {first,second,mix}=next.gallery;
        const a=mapGrades[first], b=mapGrades[second];
        sky.color.set(a[0]).lerp(tint.set(b[0]),mix);
        sky.groundColor.set(a[1]).lerp(tint.set(b[1]),mix);
        windowLight.color.set(a[2]).lerp(tint.set(b[2]),mix);
        sky.intensity=MathUtils.lerp(a[3],b[3],mix);
        windowLight.intensity=MathUtils.lerp(a[4],b[4],mix);
        const sunset=(first==='dusk'?1-mix:0)+(second==='dusk'?mix:0);
        windowLight.position.copy(galleryWindow);
        windowLight.position.y*=1-.65*sunset;
        windowLight.position.normalize().multiplyScalar(fixture.windowDistance);
        lamp.intensity=.42*MathUtils.lerp(a[5],b[5],mix)*scale**lamp.decay*fixture.gain;
        lamp.color.set('#ffcf9c');
        coldRim.color.set('#abcad3');
        coldRim.intensity=MathUtils.lerp(a[6],b[6],mix);
      }
    }
    const shadowBlend=MathUtils.smoothstep(source.intensity,.10,.24);
    const weights=profile?{window:1-shadowBlend,lamp:shadowBlend}:shadowWeights(source.intensity);
    if(kind==='map') {
      weights.window*=.48;
      weights.lamp*=.46;
    }
    let low = false;
    try { low = !!profile && localStorage.getItem('v12:desk-quality:1') === 'low'; } catch {}
    const resolution = pixels => low ? Math.max(512, pixels / 2) : pixels;
    tuneShadow(windowLight, weights.window, resolution(compact ? 1024 : fixture.desktopShadow), compact ? (profile?2.2:1.5) : (profile?2.85:2.2));
    tuneShadow(lamp, weights.lamp, resolution(compact ? 1024 : isRoom || kind === 'map' ? 2048 : 1536), compact ? (profile?2.1:1.5) : (profile?2.55:2.2));
    Object.assign(canvas.dataset, {
      lightScene: kind, lightTime: next.time, lightMode: next.mode,
      lightApplied: JSON.stringify({
        from: next.light.from, to: next.light.to, weight: next.light.weight,
        backdrop: backdropColor.getHexString(),
        window: { color: windowLight.color.getHexString(), intensity: windowLight.intensity, position: windowLight.position.toArray() },
        ambient: { sky: sky.color.getHexString(), ground: sky.groundColor.getHexString(), intensity: sky.intensity },
        lamp: { color: lamp.color.getHexString(), intensity: lamp.intensity, sharedIntensity: source.intensity,
          position: lamp.position.toArray(), target: lamp.target.position.toArray(),
          angle: lamp.angle, penumbra: lamp.penumbra },
        shadow: weights,
        rim: coldRim?{color:coldRim.color.getHexString(),intensity:coldRim.intensity,position:coldRim.position.toArray()}:null,
        rig: isRoom ? 'v17-room' : kind === 'map' ? 'v17-pinboard' : kind,
        shadowCasters:Number(windowLight.castShadow)+Number(lamp.castShadow),
      }),
    });
    return true;
  }

  function recordFrame() {
    const map = windowLight.castShadow ? windowLight.shadow.map : lamp.shadow.map;
    canvas.dataset.lightQuality = compact ? 'compact' : 'desktop';
    canvas.dataset.lightBuffer = `${canvas.width}x${canvas.height}`;
    canvas.dataset.lightShadowMap = map ? `${windowLight.castShadow ? 'window' : 'lamp'}:${map.width}x${map.height}` : 'none';
  }

  function dispose() { unsubscribe(); lamp.shadow.dispose(); }
  return { fit, apply, recordFrame, dispose, focus: amount => { sky.intensity = roomAmbient * (1 - .18 * amount); } };
}
