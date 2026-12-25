const siteHeader=document.querySelector('header')
if(siteHeader && 'ResizeObserver' in window){
  const syncHeader=()=>document.documentElement.style.setProperty('--header-height',siteHeader.offsetHeight+'px')
  syncHeader()
  new ResizeObserver(syncHeader).observe(siteHeader)
}
document.addEventListener('submit',async event=>{
  const form=event.target
  if(!form.matches('.enquiry'))return
  event.preventDefault()
  const data=Object.fromEntries(new FormData(form))
  const status=form.querySelector('output')
  const button=form.querySelector('button')
  if(data.website || button.disabled)return
  if(['name','message','subject'].some(k=>!data[k].trim())){
    status.textContent=form.dataset.invalid
    return
  }
  if(form.dataset.mode==='draft'){
    const body=data.name+' <'+data.email+'>\n\n'+data.message
    status.textContent=form.dataset.draft
    location.href=document.querySelector('aside a[href^="mailto:"]').href+
      '?subject='+encodeURIComponent(data.subject)+'&body='+encodeURIComponent(body)
    return
  }
  button.disabled=true
  status.textContent='…'
  try{
    const response=await fetch('/api/contact',{method:'POST',redirect:'error',
      headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
    if(response.status!==204)throw Error()
    form.reset()
    status.textContent=form.dataset.ok
  }catch{status.textContent=form.dataset.error}
  finally{button.disabled=false}
})
