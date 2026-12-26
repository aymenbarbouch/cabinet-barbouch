const head = document.querySelector('header'), menu = head.querySelector('.menu'), form = document.querySelector('.enquiry')
const lang = document.documentElement.lang
document.documentElement.classList.add('js')
function toggle(open) {
 menu.setAttribute('aria-expanded',String(open))
 head.classList.toggle('open',open)
}
menu.onclick=()=>{toggle(!head.classList.contains('open'));if(head.classList.contains('open'))head.querySelector('nav a').focus({preventScroll:true})}
document.addEventListener('click',e=>{if(!menu.contains(e.target))toggle(false)})
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&head.classList.contains('open')){toggle(false);menu.focus()}})
head.addEventListener('focusout',e=>{if(e.relatedTarget&&!head.contains(e.relatedTarget))toggle(false)})
const measure=()=>document.documentElement.style.setProperty('--header-clearance',head.offsetHeight+12+'px')
measure()
if(window.ResizeObserver)new ResizeObserver(measure).observe(head)
else window.addEventListener('resize',measure)
const grid=document.querySelector('#expertises .practice-grid')
if(grid){
 const more=document.createElement('button')
 more.type='button'
 more.className='more'
 more.textContent=lang==='fr'?'Voir les 10 expertises':lang==='en'?'View all 10 practice areas':'查看全部十个业务领域'
 grid.after(more)
 more.onclick=()=>{grid.classList.add('full');more.remove();grid.children[4].focus({preventScroll:true});grid.children[4].scrollIntoView({block:'nearest'})}
}
const statusText=form.querySelector('output'),recipient=document.querySelector('#contact a[href^="mailto:"]').href
const entry=()=>Object.fromEntries(new FormData(form))
const body=d=>d.name+' <'+d.email+'>\n\n'+d.message
form.addEventListener('submit',e=>{
 e.preventDefault()
 const d=entry()
 if(d.website)return
 if(!d.name.trim()||!d.subject.trim()||!d.message.trim()){statusText.textContent=form.dataset.invalid;return}
 location.href=recipient+'?subject='+encodeURIComponent(d.subject)+'&body='+encodeURIComponent(body(d))
})
form.querySelector('.copy').onclick=async()=>{
 const d=entry(),msg=d.subject+'\n'+body(d)
 if(!d.message.trim()){form.elements.message.focus();return}
 try{await navigator.clipboard.writeText(msg);statusText.textContent=form.dataset.copied}
 catch{
  const area=document.createElement('textarea')
  statusText.textContent=form.dataset.manual
  area.readOnly=true;area.value=msg;area.setAttribute('aria-label',form.dataset.manual)
  statusText.append(area);area.select()
 }
}
const key='bb-language-handoff'
document.querySelectorAll('.langs a').forEach(a=>{
 a.addEventListener('click',e=>{
  if(e.ctrlKey||e.shiftKey||e.metaKey||e.altKey)return
  e.preventDefault()
  const dest=new URL(a.href)
  const d=entry()
  if(d.subject===form.elements.subject.defaultValue)delete d.subject
  const editing=!!(d.name||d.email||d.subject||d.message)
  const anchor=['contact','expertises','faq','guide'].find(id=>{
   const el=document.getElementById(id)
   if(!el)return false
   const rect=el.getBoundingClientRect()
   return rect.top<head.offsetHeight+130&&rect.bottom>head.offsetHeight
  })
  dest.hash=anchor||(editing?'contact':'')
  if(dest.pathname===location.pathname){if(dest.hash)location.hash=dest.hash;return}
  if(editing){
   try{sessionStorage.setItem(key,JSON.stringify({d,path:dest.pathname,until:Date.now()+30000}))}
   catch{if(!confirm(lang==='fr'?'Le changement de langue effacera votre brouillon. Continuer ?':lang==='en'?'Changing language will clear your draft. Continue?':'切换语言将清空草稿。是否继续？'))return}
  }
  location.assign(dest)
 })
})
try{
 const saved=JSON.parse(sessionStorage.getItem(key))
 sessionStorage.removeItem(key)
 if(saved&&saved.path===location.pathname&&Date.now()<saved.until){
  for(const k of ['name','email','subject','message'])if(k in saved.d)form.elements[k].value=saved.d[k]
 }
}catch{}
