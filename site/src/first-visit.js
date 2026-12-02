import content from './content.json';
import contentSite from './content-site.json';
import { storyLink, eventKey } from './scene/map-data.js';

export const firstStory = content.stories.find(story => story.id === 'P110');
export const firstEvent = storyLink(firstStory.id);
export const firstPersonIntent = firstEvent ? {
  kind: 'person',
  alias: firstEvent.alias,
  highlight: eventKey(firstEvent),
  fromFeatured: true,
} : null;

export const storyOpening = '做活动计分页面时，误点怎么处理，迟到怎么录分？';

const cards = contentSite.sections.flatMap(section => section.cards);
const work = (id, status, summary) => {
  const card = cards.find(item => item.piece_id === id);
  return { id, title: card.title, date: card.date, status, summary };
};

export const firstWork = work('C2-MAKE-02', '内部运行', '活动网站当时已在自有服务器上运行，校方入口接入仍待确认。');
export const nextWork = work('C2-MAKE-03', '项目管理记录', '回看我怎样用 Codex 拆任务、读仓库和整理项目进展。');

export const deskEntries = [
  { id: 'story', label: '读故事', detail: firstStory.title },
  { id: 'people', label: '看人物与事件', detail: firstEvent ? firstEvent.alias + '的时间线' : '公开人物档案' },
  { id: 'work', label: '看近况与作品', detail: '给活动网站找服务器' },
];
