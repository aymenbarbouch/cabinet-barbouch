// Cloudflare Pages. Configure SITE_ORIGIN, CONTACT_FROM, CONTACT_TO,
// EMAIL_ACCOUNT_ID and the server-only EMAIL_API_TOKEN secret before enabling.
export async function onRequestPost({request, env}) {
  const reply = status => new Response(null, {status, headers: {'Cache-Control':'no-store'}})
  const { SITE_ORIGIN, CONTACT_FROM, CONTACT_TO, EMAIL_ACCOUNT_ID, EMAIL_API_TOKEN } = env
  if (!SITE_ORIGIN || !CONTACT_FROM || !CONTACT_TO || !EMAIL_ACCOUNT_ID || !EMAIL_API_TOKEN) return reply(503)
  const origin = new URL(request.url).origin
  if (origin !== SITE_ORIGIN.replace(/\/$/,'') || request.headers.get('Origin') !== origin) return reply(403)
  if (request.headers.get('Content-Type') !== 'application/json') return reply(415)
  const length = Number(request.headers.get('Content-Length'))
  if (!length || length > 12000) return reply(413)
  const data = await request.json().catch(()=>null)
  if (!data || data.website !== '') return reply(400)
  const limits = {name:100,email:254,subject:120,message:1200}
  for (const [k,max] of Object.entries(limits)) {
    const field = data[k]
    if (typeof field !== 'string' || !field.trim() || field.length > max ||
        (k !== 'message' && /[\r\n]/.test(field))) return reply(400)
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email)) return reply(400)
  try {
    const response = await fetch('https://api.cloudflare.com/client/v4/accounts/'+EMAIL_ACCOUNT_ID+'/email/sending/send',{
      method:'POST', headers:{Authorization:'Bearer '+EMAIL_API_TOKEN,'Content-Type':'application/json'},
      body:JSON.stringify({from:CONTACT_FROM,to:CONTACT_TO,subject:'BARBOUCH — '+data.subject,
        text:data.name+' <'+data.email+'>\n\n'+data.message}), signal:AbortSignal.timeout(10000)
    })
    const result = await response.json()
    return reply(response.ok && result.success && !result.result?.failed?.length ? 204 : 502)
  } catch { return reply(502) }
}
