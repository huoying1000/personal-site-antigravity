import { useEffect, useRef, useState, createElement as h } from 'react';
import { v17MediaPath } from './v17-clock.mjs';

const sunlit = new Set(['morning','noon','afternoon','dusk']);
const lamplit = new Set(['night','late_night']);
let maskIndex;

function maskURL(base, name) {
  return 'url("'+new URL(base+'v17/masks/'+name,document.baseURI).href+'")';
}

export function AmbientLife({frame,active,period,fit,base}) {
  const [inView,setInView]=useState(false);
  const [index,setIndex]=useState(null);
  useEffect(()=>{
    if(!active || !frame.current) return;
    const observer=new IntersectionObserver(([entry])=>setInView(entry.isIntersecting));
    observer.observe(frame.current);
    return ()=>observer.disconnect();
  },[active,frame]);
  useEffect(()=>{
    if(!active||!inView) return;
    let current=true;
    maskIndex ??= fetch(base+'v17/masks/index.json').then(response=>{
      if(!response.ok)throw new Error('Ambient mask index unavailable');
      return response.json();
    }).catch(()=>{
      maskIndex=null;
      return null;
    });
    void maskIndex.then(result=>{if(current)setIndex(result);});
    return ()=>{current=false;};
  },[active,inView,base]);

  const masks=index?.[fit]?.[period];
  if(!active||!inView||!masks)return null;
  const narrow=fit==='narrow';
  const picture='url("'+v17MediaPath(base,'plate',period,fit)+'")';
  const mask=channel=>({maskImage:maskURL(base,masks[channel])});
  const steam=period==='predawn'||period==='morning';
  const windowLight=sunlit.has(period);
  return h('div',{key:period,className:'gallery-life','aria-hidden':true,'data-life':period,'data-fit':fit},
    h('div',{className:'gallery-curtain',style:mask('curtain_mask')},h('span',{style:{backgroundImage:picture}})),
    windowLight&&h('div',{className:'gallery-leaf',style:mask('leaf_shadow_mask')}),
    windowLight&&h('div',{className:'gallery-dust',style:mask('sunbeam_mask')},h(Motes,{count:narrow?20:40,steam:false})),
    steam&&h('div',{className:'gallery-steam',style:{'--cup':maskURL(base,masks.cup_mask)}},h(Motes,{count:narrow?12:24,steam:true})),
    lamplit.has(period)&&h('div',{className:'gallery-lamp'}));
}

function Motes({count,steam}) {
  const canvas=useRef(null);
  useEffect(()=>{
    const element=canvas.current;
    const context=element.getContext('2d');
    if(!context)return;
    const narrow=count<24;
    const particles=Array.from({length:count},(_,index)=>({
      phase:((index*37)%101)/101,
      side:((index*83+13)%103)/103,
    }));
    let frame;
    const start=performance.now();
    function draw(){
      const time=(performance.now()-start)/1000;
      const {width,height}=element;
      context.clearRect(0,0,width,height);
      context.fillStyle=steam?'#f6efe6':'#fff6d1';
      for(const {phase,side} of particles) {
        const progress=(phase+time/(steam?4+side*2:11+side*8))%1;
        context.globalAlpha=Math.sin(progress*Math.PI)*(steam?.14:.52);
        const x=steam?(narrow?.40:.38)+.022*side+.016*progress:.94*side+.018*progress;
        const y=steam?(narrow?.397:.435)-progress*.073:.10+phase*.66-.09*progress;
        const radius=steam?(.55+side*.9)*(1+progress):.28+phase*.64;
        context.beginPath();
        context.arc(x*width,y*height,radius,0,2*Math.PI);
        context.fill();
      }
      frame=setTimeout(draw,50);
    }
    draw();
    return ()=>clearTimeout(frame);
  },[count,steam]);
  return h('canvas',{ref:canvas,width:320,height:180,'data-particles':count});
}
