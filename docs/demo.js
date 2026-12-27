const get=k=>{try{return JSON.parse(sessionStorage.getItem(k))||[]}catch(e){return[]}},add=(k,v)=>sessionStorage.setItem(k,JSON.stringify([...get(k),v]));
function note(t){const n=document.createElement('div');n.textContent=t||'Демо: это действие работает только в полной версии';n.style.cssText='position:fixed;left:16px;right:16px;bottom:16px;padding:12px;background:#1a1c23;color:#fff;border-radius:8px;z-index:99999;text-align:center';document.body.appendChild(n);setTimeout(()=>n.remove(),2500)}
window.confirm=window.confirm.bind(window);
window.fetch=async url=>{if(String(url).includes('submit_answers')){let ok=0;for(const id in KEY){if(!KEY[id])continue;const a=[...document.querySelectorAll(`[name="answer_${id}"]`)].filter(e=>!/radio|checkbox/.test(e.type)||e.checked).map(e=>e.value.trim().toLowerCase());if(String(a.sort())===String(KEY[id]))ok++}sessionStorage.setItem('score',ok+' из '+Object.keys(KEY).length)}const max=Object.keys(KEY).length;return new Response(JSON.stringify({success:true,status:'success',score:ok,max_score:max,percentage:ok/max*100}),{headers:{'Content-Type':'application/json'}})};
const card=b=>b.closest('.test-card,.user-card,.group-card,.message-item,li,tr'),sig=e=>PAGE+':'+e.textContent.replace(/\s+/g,' ').trim();
addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();const f=e.target,d=new FormData(f),to=f.getAttribute('action')||'',c=card(f);
 if(/удалить/i.test(f.textContent)&&c){add('gone',sig(c));c.remove();return note('Удалено')}
 if(PAGE==='create_user'){const name=[d.get('first_name'),d.get('last_name')].join(' ').trim()||d.get('username');if(!name)return note('Введите имя или логин');add('users',{name,role:d.get('role')||d.get('user_type')||'student'});location.href='users.html';return}
 if(PAGE==='compose'){const t=d.get('content');if(!t)return note('Введите текст сообщения');add('mail',t);location.href='all_messages-'+ROLE+'.html';return}
 if(PAGE==='question_create'&&d.get('title')){add('tests',d.get('title'));location.href='select_test-teacher.html';return}
 if(/\.html/.test(to)){sessionStorage.setItem('draft',JSON.stringify([...d]));location.href=to;return}
 note()},true);
addEventListener('click',e=>{const a=e.target.closest('a[href]');if(a){const h=a.getAttribute('href');if(h.startsWith('#demo')||h.startsWith('/')){e.preventDefault();note()}}},true);
addEventListener('DOMContentLoaded',()=>{
 document.querySelectorAll('.test-card,.user-card,.group-card,.message-item,li,tr').forEach(c=>{if(get('gone').includes(sig(c)))c.remove()});
 const block=(box,text)=>{if(!box)return;const d=document.createElement('div');d.className='test-card';d.style.cssText='padding:12px;margin:8px 0;border:1px solid #8886;border-radius:8px';d.textContent=text;box.appendChild(d)};
 if(PAGE==='select_test')get('tests').forEach(t=>block(document.querySelector('.test-card')?.parentElement,t));
 if(PAGE==='users')get('users').forEach(u=>block(document.querySelectorAll('.column')[/admin/.test(u.role)?0:/teacher/.test(u.role)?1:2],u.name));
 if(PAGE==='all_messages')get('mail').forEach(t=>block(document.querySelector('.message-system .main-content'),t));
 const s=sessionStorage.getItem('score');if(PAGE==='test_results'&&s)note('Ваш результат: '+s);
});