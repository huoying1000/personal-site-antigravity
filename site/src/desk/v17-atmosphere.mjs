import * as T from 'three';

// Project a moving leaf mask through the exported mullion plane. Applying it
// at the receiver avoids coplanar overlays and keeps moving sheets registered.
export function createAtmosphere(scene, fit, lighting, receivers) {
  const vec = a => new T.Vector3(...a);
  const {casters, profiles} = lighting;
  const fixture = profiles.night.lamp;
  const start = vec(fixture.position), end = vec(fixture.target);
  const axis = end.clone().sub(start).normalize();
  const distance = end.distanceTo(start);
  const uniforms = {
    seconds: {value: 0}, daylight: {value: 0}, lamplight: {value: 0},
    sunDir: {value: vec(profiles.afternoon.sun.fromTarget)},
    pane: {value: vec(casters.planeCenter)}, paneN: {value: vec(casters.normal)},
    paneU: {value: vec(casters.u)}, paneV: {value: vec(casters.v)},
    pitch: {value: casters.mullionPitch}, aperture: {value: start},
    lampAxis: {value: axis}, lampLength: {value: distance}, pixelScale: {value: 1},
    aim: {value: end},
  };
  const hooks = [];
  for (const material of receivers) {
    const previous = material.onBeforeCompile;
    const cacheKey = material.customProgramCacheKey();
    material.customProgramCacheKey = () => cacheKey + '/v17-leaf-projection';
    material.onBeforeCompile = function(shader, renderer) {
      previous.call(this, shader, renderer);
      Object.assign(shader.uniforms, uniforms);
      shader.vertexShader = 'varying vec3 receiverWorld;\n' + shader.vertexShader.replace(
        '#include <project_vertex>', '#include <project_vertex>\nreceiverWorld=(modelMatrix*vec4(transformed,1.)).xyz;');
      shader.fragmentShader = `
        varying vec3 receiverWorld;
        uniform vec3 pane, paneN, paneU, paneV, sunDir;
        uniform float seconds, pitch, daylight;
        float leafProjection(vec3 w) {
          float t = dot(pane-w,paneN)/max(.16,dot(sunDir,paneN));
          vec3 hit = w+t*sunDir-pane;
          vec2 p = vec2(dot(hit,paneU),dot(hit,paneV));
          vec2 bar = abs(fract(p/pitch+.5)-.5)*pitch;
          float opening = smoothstep(.006,.022,min(bar.x,bar.y));
          vec2 drift = vec2(.014*sin(seconds*.55+p.y*9.),.009*cos(seconds*.44+p.x*11.));
          vec2 q = p + drift;
          float veins = sin(q.x*67.+q.y*41.+1.7*sin(q.y*39.))
                      + .73*cos(q.x*94.-q.y*62.) + .54*sin(q.y*115.+q.x*15.);
          float cluster = smoothstep(-.7,1.,sin(q.x*16.-q.y*14.)+.5*cos(q.y*33.));
          float leaves = smoothstep(-.35,1.1,veins)*cluster;
          float footprint = exp(-dot(p*vec2(3.,4.),p*vec2(3.,4.)));
          return opening*footprint*(.035-.125*leaves)*daylight
                 *(1.-smoothstep(.085,.15,w.y))*step(0.,t);
        }
      ` + shader.fragmentShader.replace('#include <opaque_fragment>',
        'outgoingLight *= 1.0 + leafProjection(receiverWorld);\n#include <opaque_fragment>');
    };
    hooks.push([material, previous]);
  }

  // Seed each mote once within a beam cross-section; the shader moves it in
  // metres, so depth testing and camera parallax agree with the book.
  const count = fit === 'narrow' ? 16 : 42;
  const seeds = new Float32Array(count*3);
  let seed = 170122;
  for (let i=0; i<seeds.length; i++) {
    seed = (Math.imul(seed,1664525)+1013904223)>>>0;
    seeds[i] = seed/4294967296;
  }
  const dustGeometry = new T.BufferGeometry();
  dustGeometry.setAttribute('position',new T.BufferAttribute(seeds,3));
  const dust = new T.Points(dustGeometry,new T.ShaderMaterial({
    uniforms, transparent:true, depthWrite:false, blending:T.AdditiveBlending,
    vertexShader:`
      uniform vec3 aperture, aim, sunDir;
      uniform float seconds, daylight, lamplight, pixelScale;
      varying float intensity;
      void main() {
        float h = .07+.87*position.z;
        vec3 source = mix(aim + .55*sunDir,aperture,lamplight);
        vec3 dir = normalize(aim-source);
        vec3 side = normalize(cross(dir,vec3(0.,1.,0.)));
        vec3 up = cross(side,dir);
        float angle = position.x*6.2832;
        float radius = sqrt(position.y)*mix(.123,.014+.125*h,lamplight);
        vec2 drift = .007*vec2(sin(seconds*.48+angle)+.31*sin(seconds*.71+h*25.),
                                  cos(seconds*.39+h*19.)+.42*sin(seconds*.64+angle));
        vec2 r = radius*vec2(cos(angle),sin(angle))+drift;
        vec3 w = mix(source,aim,h)+side*r.x+up*r.y;
        gl_Position = projectionMatrix*viewMatrix*vec4(w,1.);
        gl_PointSize = pixelScale*mix(2.5,5.5,position.x);
        intensity = (.12+.16*position.z)*(1.-smoothstep(.76,1.07,length(r)/mix(.123,.014+.125*h,lamplight)))
                  *smoothstep(.012,.045,w.y)*clamp(daylight+lamplight,0.,1.);
      }`,
    fragmentShader:`varying float intensity;
      void main(){float r=length(gl_PointCoord*2.-1.);gl_FragColor=vec4(1.,.79,.51,intensity*(1.-smoothstep(.06,1.,r)));}`,
  }));
  dust.frustumCulled=false;
  dust.renderOrder=4;
  const cone = new T.Mesh(new T.ConeGeometry(distance*.46,distance,48,1,false),new T.ShaderMaterial({
    uniforms,transparent:true,depthWrite:false,side:T.FrontSide,blending:T.AdditiveBlending,
    vertexShader:`varying vec3 world; void main(){world=(modelMatrix*vec4(position,1.)).xyz;
      gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);}`,
    fragmentShader:`varying vec3 world; uniform vec3 aperture,lampAxis;
      uniform float lampLength,lamplight;
      void main(){
        vec3 ray=normalize(world-cameraPosition);
        float scatter=0.;
        // Integrate only through the bounded beam, tapering before the paper.
        for(int i=0;i<10;i++){
          vec3 p=world+ray*(float(i)+.5)*lampLength*.068-aperture;
          float h=dot(p,lampAxis)/lampLength;
          float radius=length(p-lampAxis*h*lampLength)/max(.001,h*lampLength*.46);
          float lobe=1.-smoothstep(.08,1.,radius);
          scatter+=lobe*smoothstep(.012,.12,h)*(1.-smoothstep(.76,1.,h))*(1.-.47*h);
        }
        gl_FragColor=vec4(1.,.68,.34,scatter*.034*lamplight);
      }`,
  }));
  cone.position.copy(start).lerp(end,.5);
  cone.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),axis);
  cone.renderOrder=3;
  scene.add(cone,dust);
  let day=0, night=0, enabled=false;
  function update(seconds,active,pixelScale) {
    enabled=active;
    uniforms.seconds.value=seconds;
    uniforms.daylight.value=active?day:0;
    uniforms.lamplight.value=active?night:0;
    uniforms.pixelScale.value=pixelScale;
    dust.visible=active; cone.visible=active && night>.001;
  }
  return {
    light(direction,irradiance,weight) {
      uniforms.sunDir.value.copy(direction).normalize();
      day=T.MathUtils.smoothstep(irradiance,0,2.3);
      night=T.MathUtils.smoothstep(weight,.25,1);
    },
    update,
    info:()=>({enabled,motes:dust.visible?count:0,cone:cone.visible,day,night,seconds:uniforms.seconds.value}),
    dispose() {
      scene.remove(cone,dust);
      for(const object of [cone,dust]){object.geometry.dispose();object.material.dispose();}
      for(const [material,previous] of hooks){material.onBeforeCompile=previous;delete material.customProgramCacheKey;}
    },
  };
}
