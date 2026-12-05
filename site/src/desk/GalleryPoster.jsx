import { useEffect, useState } from 'react';
import { v17MediaPath } from './v17-clock.mjs';

export default function GalleryPoster({base,fit,clock,manual,reduced,onError,mediaPath=v17MediaPath}) {
  const [shown,setShown]=useState(()=>({...clock,fit}));
  const [fade,setFade]=useState(null);
  const {first,second,mix}=clock;
  useEffect(()=>{
    let cancel=false, timeout;
    const different=shown.fit!==fit || shown.first!==first || shown.second!==second;
    if(!different && shown.mix===mix)return;
    const images=different ? [...new Set([first,second])].map(key=>{
      const image=new Image();
      image.src=mediaPath(base,'poster',key,fit);
      return image.decode();
    }) : [];
    void Promise.all(images).then(()=>{
      if(cancel)return;
      const previous=shown.mix>=.5?shown.second:shown.first;
      if(manual&&!reduced&&shown.fit===fit&&previous!==first){
        setFade({previous,first,fit});
        timeout=setTimeout(()=>{setFade(null);setShown({first,second,mix,fit});},480);
      }else{
        setFade(null);
        setShown({first,second,mix,fit});
      }
    }).catch(()=>{if(!cancel)onError();});
    return ()=>{cancel=true;clearTimeout(timeout);};
  },[base,fit,first,second,mix,manual,reduced,shown,onError,mediaPath]);
  const current=fade && fade.first===first ? {...shown,first:fade.previous,second:fade.first,mix:1} : shown;
  return [current.first,...(current.first===current.second?[]:[current.second])].map((key,index)=>
    <img key={current.fit+'-'+key} src={mediaPath(base,'poster',key,current.fit)}
      className={fade&&index?'gallery-poster-fade':undefined} style={index?{opacity:current.mix}:undefined}
      data-v17-poster={key} fetchPriority={index?'low':'high'} decoding="async" alt="" onError={onError} />);
}
