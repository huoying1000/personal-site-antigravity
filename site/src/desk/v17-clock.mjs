// Each stop comes from the Phase 11 Cycles exposure and asset manifest.
const day = 24 * 60;
const stops = [[420,'dawn'], [750,'noon'], [930,'afternoon'], [1065,'dusk'], [1320,'night']];
const intervals = [...stops, [stops[0][0]+day, stops[0][1]]];

export function deskV17Enabled(){
  return new URLSearchParams(location.search).get('desk') !== 'v14';
}

export function v17MediaPath(base, kind, clock, fit){
  return base+'v17/plates/'+kind+'-'+clock+'-'+fit+'.webp';
}

export function v17LightAt(minute){
  const time = (minute - stops[0][0] + day) % day + stops[0][0];
  const index = intervals.findIndex(([at]) => at > time) - 1;
  const [start, first] = intervals[index];
  const [end, second] = intervals[index + 1];
  const mix = (time-start)/(end-start);
  return mix > 0 ? {first,second,mix} : {first,second:first,mix:0};
}
