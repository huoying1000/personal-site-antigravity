import React from 'react';
import graph from './a31-public-ties.json';
import { eventKey, linkedStory } from './map-data.js';
import './a32-ties.css';

const nodes=new Map(graph.nodes.map(item=>[item.id,item]));
const types={
  public_exchange:['学习与协作','公开交流'],
  person_event:['档案扣','阅读事件'],
  event_story:['书签扣','阅读关联故事'],
};

export function tiesFor(alias,records){
  const person=nodes.get('person:'+alias);
  if(!person)return null;
  const eventEdge=graph.edges.find(edge=>edge.from===person.id&&edge.kind==='person_event');
  const event=nodes.get(eventEdge?.to);
  const storyEdge=graph.edges.find(edge=>edge.from===event?.id&&edge.kind==='event_story');
  const story=nodes.get(storyEdge?.to);
  const exchange=graph.edges.find(edge=>edge.to===person.id&&edge.kind==='public_exchange');
  if(!exchange || !event || !story)return null;
  const record=records.find(item=>item.date===event.date&&item.rank===event.rank&&item.title===event.label);
  if(!record || linkedStory(alias,record,records)?.id!==story.id.slice('story:'.length))return null;
  return {person,event,story,eventKey:eventKey(record),edges:[exchange,eventEdge,storyEdge]};
}

export default function TieControls({ties,focus,activate,onHover}){
  const exchange=ties.edges[0];
  return <div className="a32-tie-actions" role="group" aria-label="公开纽带">
    <div className="a32-tie-keys">
      {ties.edges.map(edge=>{
        const [mark,action]=types[edge.kind];
        return <button key={edge.id} type="button" data-tie-id={edge.id} data-map-focus={edge.id}
          aria-current={focus===edge.id ? 'true' : undefined}
          onPointerEnter={()=>onHover?.(edge.id)} onPointerLeave={()=>onHover?.('')}
          onFocus={()=>onHover?.(edge.id)} onBlur={()=>onHover?.('')}
          onClick={()=>activate(edge.id)}>
          <span className={'a32-mark '+edge.kind}>{mark}</span><strong>{action}</strong>
        </button>;
      })}
    </div>
    {focus===exchange.id && <div className="a32-tie-basis" role="status" data-tie-basis>
      <strong>{ties.person.label}</strong> · {exchange.label}。可沿档案扣阅读《{ties.event.label}》。
    </div>}
  </div>;
}
