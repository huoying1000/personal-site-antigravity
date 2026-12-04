// The source clock and five anchors are used by V13-05. Both D1 plates are fixed optical endpoints.
const points=[[330,.68],[720,0],[930,0],[1110,.51],[1320,1]];
export function nightMix(minute){
  const day=(minute%1440+1440)%1440;
  let index=points.findLastIndex(([time])=>time<=day);
  if(index===-1) index=points.length-1;
  const [start,a]=points[index];
  const [end,b]=points[(index+1)%points.length];
  const x=((day<start?day+1440:day)-start)/((end<=start?end+1440:end)-start);
  return a+(b-a)*x*x*(3-2*x);
}
export function duskMix(minute){
  const day=(minute%1440+1440)%1440;
  if(day<=930||day>=1320) return 0;
  const s=Math.sin(((day-930)/(1320-930))*Math.PI);
  return s*s;
}
