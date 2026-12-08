const normalize = text => String(text ?? '').normalize('NFKC').toLowerCase().replace(/[\s\p{P}\p{S}]/gu,'');
// 'connections' had two public event rows; events derived from a person's events no longer ship (20.0), so the shortcut lists nothing.
const topics = [
  {id:'work',title:'近况与作品',query:/^(最近|近况|近来|最近在(忙|做|折腾|琢磨)(什么|啥)?|这段时间(在)?(忙|做)(什么|啥)?)$/,ids:['C2-MAKE-02','C2-MAKE-03','C2-NOW-04']},
  {id:'learning',title:'学习方法',query:/^(学习|学习方法|怎么学|怎么学习|如何学习)$/,ids:['P103','P102','C2-THOUGHT-04']},
  {id:'connections',title:'人物与事件',query:/^(人物|人物与事件|关系|公开事件)$/,ids:[]},
];

export const topicButtons = topics.map(({id,title})=>({id,title}));
const byTopic = (rows, topic) => ({
  mode:'topic', topic:topic.title, items:topic.ids.flatMap(id=>{
    const row=rows.find(item=>item.id===id);
    return row ? [{...row,reason:'浏览主题「'+topic.title+'」'}] : [];
  }),
});

const grams = text => new Set(Array.from({length:Math.max(0,text.length-1)},(_,i)=>text.slice(i,i+2)));

export function lookup(rows, raw, topicId) {
  const input=normalize(raw).slice(0,80);
  const topic=topics.find(item=>item.id===topicId || item.query.test(input));
  if(topic)return byTopic(rows,topic);
  if(!input)return {mode:'idle',items:[]};
  const explicitId = rows.find(row=>normalize(row.id)===input);
  if(explicitId)return {mode:'match',items:[{...explicitId,reason:'站内编号与输入一致'}]};
  const alias=input.match(/人物\d{3}/)?.[0];
  const keywords=input.replace(/^(请|我想|帮我|能不能|哪里可以|有没有|怎么|想看看|找找|找一下|看一下)+/,'')
    .replace(/(的事情|的故事|的文章|的记录|这篇|是哪篇|在哪里|是什么|怎么做|可以吗|吗|呢)$/,'');
  const queryGrams=grams(keywords);
  const items=rows.flatMap(row=>{
    if(alias && row.id!==alias && row.alias!==alias)return [];
    if(!alias && row.kind==='person')return [];
    const title=normalize(row.title), summary=normalize(row.summary);
    const tags=[...(row.tags??[]),row.section].map(normalize);
    let score, reason;
    if(title===keywords || title===input) {score=200;reason='标题与输入一致';}
    else if(keywords.length>=2 && title.includes(keywords)){score=110;reason='标题包含「'+keywords+'」';}
    else if(keywords.length>=2 && summary.includes(keywords)){score=85;reason='公开摘要包含「'+keywords+'」';}
    else if(tags.includes(keywords)){score=70;reason='公开标签「'+keywords+'」';}
    else {
      const candidates=[...queryGrams].filter(part=>title.includes(part));
      const threshold=Math.max(2,Math.ceil(queryGrams.size*.28));
      if(candidates.length<threshold)return [];
      score=candidates.length*7;
      reason='标题关键词匹配「'+candidates.slice(0,3).join('、')+'」';
    }
    return [{score,row,reason}];
  }).sort((a,b)=>b.score-a.score||a.row.id.localeCompare(b.row.id,'zh-CN'));
  const exact=items.filter(item=>item.score>=200);
  return {mode:'match',items:(exact.length?exact:items).slice(0,3).map(({row,reason})=>({...row,reason}))};
}
