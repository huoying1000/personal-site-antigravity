export function mediaMode(){
  const mode=new URLSearchParams(location.search).get('media');
  return ['old','1','2','3','poster','plate','mix'].includes(mode)?mode:'auto';
}

export function mediaPath(base,kind,clock,fit,scale){
  const stem=kind+'-'+clock+'-'+fit;
  return scale ? base+'v15-b1/'+stem+'-'+scale+'x.webp' : base+'v14/'+stem+'.webp';
}

export function mediaScale(kind,mode,fit){
  if(mode==='old'||(mode==='poster'&&kind==='plate')||(mode==='plate'&&kind==='poster')) return 0;
  if(mode==='1')return 1;
  if(mode==='2')return 2;
  if(mode==='3')return fit==='narrow'?3:2;
  if(mode==='mix'||mode==='auto'&&fit==='narrow'&&devicePixelRatio>=2.75){
    return fit==='narrow'&&kind==='poster'?3:2;
  }
  return devicePixelRatio>1.25?2:1;
}
