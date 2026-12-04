const flags=new URLSearchParams(location.search);
const defaultGrade='paper-high';
const requested=flags.get('grade');
export const grade=['base','exposure','paper','paper-low','paper-high'].includes(requested)?requested:defaultGrade;
export const motionBuffer=flags.get('buffer')==='save';
const interpolate=(a,b,mix)=>a+(b-a)*mix;

export function paperLight(fit,weight){
  const night=.015;
  if(grade==='exposure')return {gain:interpolate(1.85,fit==='narrow'?1.34:1.10,weight),fill:night*weight};
  if(grade==='base')return {gain:1,fill:night*weight};
  const factor=grade==='paper-low'?.72:grade==='paper-high'?1.34:1;
  const daylight=fit==='narrow'?.65:.83;
  const nightBonus=fit==='narrow'?.012:.004;
  return {gain:1,fill:interpolate(daylight*factor,night+nightBonus*factor,weight)};
}

export function deskPixels(fit,width,height,dpr,phase,quality){
  const pin=Number(flags.get('pixels'));
  const density=fit==='narrow'&&(pin===2||pin===3)?pin:dpr;
  const limit=fit==='narrow'?3:2;
  const idle=Math.min(density,limit);
  const reducedCap=fit==='narrow'?2:1.5;
  const scale=quality==='low'||(motionBuffer&&phase!=='idle'&&fit==='narrow')
    ?Math.min(idle,reducedCap):idle;
  return [Math.max(1,Math.round(width*scale)),Math.max(1,Math.round(height*scale))];
}

export function shadowSize(quality){
  const forced=Number(flags.get('shadow'));
  return forced===768||forced===1024||forced===1536||forced===2048?forced:quality==='low'?1024:2048;
}
