const prices=[21.22, 18.22, 14.75, 28.81, 23.86, 24.74, 55.2, 35.38, 29.79, 32.8, 32.8, 27.77, 34.49, 27.94, 22.56, 25.18, 32.96, 47.98, 37.69, 33.21, 32.53, 29.08, 30.1, 27.74, 25.35, 27.15, 28.63, 21.27, 17.85, 18.79, 22.69, 30.34, 41.53, 107.34, 87.57, 36.08, 42.89, 37.75, 30.6, 32.37, 57.28, 55.12, 57.53, 53.25, 48.23, 33.42, 32.38, 33.19];
const el=id=>document.getElementById(id);
const groups={projects:'All projects',energy:'Energy systems',ml:'Machine learning',automation:'Automation',electronics:'Electronics',industrial:'Maintenance',code:'With code'};
let current='projects',last='';
const cards=[...document.querySelectorAll('.card')];
for(const [id,title] of Object.entries(groups)){
 const link=document.createElement('a');
 link.href='#'+id;link.textContent=title;link.className='filter';link.style.textDecoration='none';link.id='filter-'+id;
 el('filters').append(link);
}
const original=document.title;
function route(){
 const id=location.hash.slice(1),detail=el('case-'+id);
 document.querySelectorAll('.case').forEach(item=>item.hidden=item!==detail);
 el('home').hidden=!!detail;
 if(detail){
 document.title=detail.querySelector('h1').textContent+' | Mohammad Ali Sherafat';
 detail.querySelectorAll('.back').forEach(a=>a.href='#'+current);
 last=id;window.scrollTo(0,0);detail.tabIndex=-1;detail.focus({preventScroll:true});return;
 }
 document.title=original;
 current=Object.hasOwn(groups,id)?id:'projects';
 let count=0;
 for(const card of cards){
 card.hidden=current!=='projects'&&!card.dataset.group.split(' ').includes(current);
 if(!card.hidden) count++;
 }
 el('count').textContent=count+' projects';
 for(const key in groups){
 const a=el('filter-'+key);a.classList.toggle('active',key===current);
 if(key===current)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');
 }
 if(id==='about')el('about').scrollIntoView();
 else if(id){
 const target=last&&el('card-'+last);
 if(target&&!target.hidden){target.focus({preventScroll:true});target.scrollIntoView({block:'center'})}
 else el('projects').scrollIntoView();
 }else window.scrollTo(0,0);
 last='';
}
window.addEventListener('hashchange',route);
if('scrollRestoration' in history)history.scrollRestoration='manual';
route();
function replay(e){
 let b=+el('buy').value,s=+el('sell').value;
 if(b>=s){if(e?.target===el('buy'))s=b+1;else b=s-1}
 el('buy').value=b;el('sell').value=s;
 el('buyValue').textContent='$'+b;el('sellValue').textContent='$'+s;
 let full=true,cash=0,n=0,marks='',chart='';
 const x=i=>42+i*12.3,y=p=>182-1.5*p;
 for(const p of [0,50,100])chart+='<path stroke="#d8e6e1" d="M40 '+y(p)+'H625"/><text x="0" y="'+(y(p)+5)+'">'+p+'</text>';
 for(const p of [b,s])chart+='<path stroke="'+(p===b?'#00765c':'#a44920')+'" stroke-dasharray="6 6" d="M40 '+y(p)+'H625"/>';
 prices.forEach((p,i)=>{
 if(full&&(p>=s||i===47)){full=false;cash+=p*.9;n++;marks+='<rect fill="#ad501c" x="'+(x(i)-5)+'" y="'+(y(p)-5)+'" width="10" height="10"><title>Sell at hour '+i+'</title></rect>'}
 else if(!full&&p<=b&&i<47){full=true;cash-=p/.9;n++;marks+='<circle fill="#00765c" cx="'+x(i)+'" cy="'+y(p)+'" r="5"><title>Buy at hour '+i+'</title></circle>'}
 });
 el('plot').innerHTML=chart+'<polyline fill="none" stroke="#1b4547" stroke-width="2.4" points="'+prices.map((p,i)=>x(i)+','+y(p)).join(' ')+'"/>'+marks+'<text x="40" y="207">Hour 0</text><text x="310" y="207">24</text><text x="604" y="207">47</text>';
 el('cash').textContent=cash.toLocaleString('en-US',{style:'currency',currency:'USD'});el('trades').textContent=n;
}
['buy','sell'].forEach(id=>el(id).addEventListener('input',replay));
el('reset').onclick=()=>{el('buy').value=34;el('sell').value=64;replay()};
replay();

function showFeedback(){
 const index=Number(el('command').value)*2+Number(el('feedback').value);
 const states=[
 ['Stopped','Both the command and running feedback are off.'],
 ['Unexpected running feedback','Running feedback remains on despite the absence of a run command.'],
 ['Start unconfirmed','The PLC requested a start. Running feedback is still absent.'],
 ['Running','The run command and running feedback agree.']
 ];
 el('signalStatus').textContent=states[index][0];
 el('signalStatus').style.color=index===1||index===2?'#99400d':'#006f5b';
 el('signalNote').textContent=states[index][1];
}
for(const id of ['command','feedback'])el(id).addEventListener('change',showFeedback);
showFeedback();
