import { BoxGeometry, Group, Mesh, MeshStandardMaterial } from 'three';
import { buildPinboard, cardPose, corkSurface, cottonCard, printTexture, stockThickness, turnedPin } from './map-craft.mjs';

export function createMapTable(maxAniso) {
  const table = new Group();
  table.name = 'Walnut_Cork_Board';
  buildPinboard(table, 1.82, 1.10, null, maxAniso);
  const rail = new Group();
  rail.name = 'Timeline_Rail';
  const material = new MeshStandardMaterial({ color:'#ad8c5d', metalness:.60, roughness:.39 });
  const rule = (w,d,x,z) => {
    const bar=new Mesh(new BoxGeometry(w,.003,d),material);
    bar.position.set(x,corkSurface+.002,z);
    bar.castShadow=bar.receiveShadow=true;
    rail.add(bar);
  };
  rule(1.51,.009,0,-.242);
  for(let i=0;i<13;i++) rule(.003,i%3?.014:.023,-.72+i*.12,-.230);
  table.add(rail);
  return { table, rail };
}

function lines(context, title, max, limit) {
  const result = [''];
  for (const char of title) {
    const last = result.length - 1;
    if (context.measureText(result[last] + char).width <= max) result[last] += char;
    else if (result.length < limit) result.push(char);
    else {
      result[last] = result[last].slice(0, -1) + '…';
      break;
    }
  }
  return result;
}

function cardPrint(record, maxAniso) {
  return printTexture(832,528,(ctx,w,h)=>{
    const person=record.font==='person';
    ctx.fillStyle=person?'#68806b':'#a47753';
    ctx.fillRect(0,0,w,78);
    ctx.fillStyle='#f4ecd9';
    ctx.font='33px "Microsoft YaHei", sans-serif';
    ctx.fillText(record.note,39,51,person?538:710);
    if(person){
      ctx.textAlign='right';
      ctx.font='33px Consolas, monospace';
      ctx.fillText(record.id.slice(-3),w-38,51,115);
      ctx.textAlign='start';
    }
    ctx.fillStyle='#332f25';
    ctx.font=person?'600 90px "Songti SC","SimSun",serif':'600 58px "Microsoft YaHei",sans-serif';
    lines(ctx,record.title,w-82,person?1:3).forEach((part,i)=>ctx.fillText(part,40,220+i*70,w-82));
    ctx.strokeStyle='#ad8b60'; ctx.lineWidth=1.5;
    ctx.strokeRect(21,18,w-42,h-36);
    if(record.link&&!person){
      ctx.fillStyle='#7e4735';
      ctx.font='34px "Microsoft YaHei",sans-serif';
      ctx.fillText('有故事',40,469);
    }
  },maxAniso);
}

export function createMapCard(record, position, directory, maxAniso) {
  const [w,d]=directory?[.371,.235]:[.257,.282];
  const {offset,tilt}=cardPose(record.id);
  const group=new Group();
  group.position.set(position[0],corkSurface+offset,position[1]);
  group.rotation.y=tilt;
  const pivot=new Group();
  pivot.name='Paper_Hinge';
  pivot.position.z=-d/2+.020;
  const paper=cottonCard(w,d,cardPrint(record,maxAniso));
  paper.position.z=d/2-.020;
  const pin=turnedPin(directory,offset+stockThickness+.004);
  pin.position.set(0,stockThickness,-d/2+.020);
  pivot.add(paper);
  group.add(pivot,pin);
  return { group, pivot, paper };
}
