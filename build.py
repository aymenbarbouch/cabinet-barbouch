from pathlib import Path
import json, shutil, sys
from html import escape
from urllib.parse import quote
def read(name):
    return [line.split('|') for line in Path(name+'.txt').read_text().splitlines()]
copy=read('copy')
rows=read('practice')
services=read('services')
assert len(services)==20 and all(len(r)==3 for r in services)
assert len(rows)==50 and all(len(r)==3 for r in copy+rows)
langs=['fr','en','zh-Hans']
paths=['fr','en','zh']
base=sys.argv[1].rstrip('/')+'/' if len(sys.argv)>1 else ''
assert not base or base.startswith('https://')
out=Path('dist' if not base else 'release')
out.mkdir(exist_ok=True)
for f in ['style.css','bee.webp','gallery.webp']:shutil.copy(f,out)
import os, base64
# Keep the portrait out of the public repository until publication is approved.
portrait=Path('portrait.webp')
if portrait.exists():
    shutil.copy(portrait,out)
elif os.getenv('PORTRAIT_WEBP_BASE64'):
    (out/'portrait.webp').write_bytes(base64.b64decode(os.environ['PORTRAIT_WEBP_BASE64'],validate=True))
else:
    (out/'portrait.webp').unlink(missing_ok=True)
shutil.copy('contact.js',out)
direct=bool(base and os.getenv('CONTACT_MODE')=='direct')
def firm(i,pre,home=False):
    caption=['« Il est des professions que l’on exerce et d’autres qui finissent par nous habiter. »',
             '“Some professions we practise. Others, in time, become part of who we are.”',
             '“有些职业是我们所从事的工作，有些职业却在岁月中成为我们生命的一部分。”'][i]
    alt=['Portrait en noir et blanc d’un avocat en robe','Black and white portrait of a lawyer in court robes','身着律师袍的律师黑白肖像'][i]
    image=f'<img src="{pre}portrait.webp" alt="{alt}" width="618" height="810">' if (out/'portrait.webp').exists() else ''
    style='home-quote' if home else 'firm-quote'
    return f'<figure class="{style}">{image}<figcaption><blockquote>{caption}</blockquote><span class="signature" translate="no">Aymen Barbouch</span></figcaption></figure>' 

def enquiry(i):
    name,email,subject,message,send,draft,helptext,ok,error,invalid=[
      ('Nom et prénom','Adresse e-mail','Objet','Votre message','Envoyer le message','Préparer l’e-mail',
       'Votre messagerie s’ouvrira. Vérifiez le message et cliquez sur « Envoyer » dans celle-ci.',
       'Votre message a été accepté pour envoi.','Envoi non confirmé. Vous pouvez nous écrire directement à l’adresse indiquée.','Veuillez compléter tous les champs.'),
      ('Full name','Email address','Subject','Your message','Send message','Prepare email',
       'Your email app will open. Review the message and select Send there.',
       'Your message has been accepted for delivery.','Sending could not be confirmed. Please use the email address shown.','Please complete all fields.'),
      ('姓名','电子邮箱','主题','留言','发送留言','撰写邮件','将打开您的邮件应用。请核对内容后，在应用中点击“发送”。',
       '您的留言已提交，等待发送。','无法确认是否已发送。请通过页面所列的电子邮箱联系我们。','请填写所有字段。')][i]
    return f"""<form class="enquiry" method="post" action="/api/contact" data-mode="{'direct' if direct else 'draft'}"
      data-draft="{helptext}" data-ok="{ok}" data-error="{error}" data-invalid="{invalid}">
      <label>{name}<input required name="name" maxlength="100" autocomplete="name"></label>
      <label>{email}<input required type="email" name="email" maxlength="254" pattern=".+@.+[.].+" autocomplete="email"></label>
      <label>{subject}<input required name="subject" maxlength="120"></label>
      <label>{message}<textarea required name="message" rows="5" maxlength="1200"></textarea></label>
      <input hidden name="website" autocomplete="off">
      <button class="btn" type="submit">{send if direct else draft}</button>
      <output aria-live="polite">{'' if direct else helptext}</output>
    </form>"""

news=[json.loads(p.read_text()) for p in sorted(Path('news').glob('*.json'),reverse=True)]
news=[n for n in news if n.get('approved') is True or (not base and n.get('approved') is False)]
def path(i,k):
    if k==0:return ['index.html','en/index.html','zh/index.html'][i]
    name=([['','cabinet','expertises','actualites','contact'],['','firm','practice','updates','contact'],['','关于我们','业务领域','法律动态','联系']][i][k] if k<5 else rows[(k-5)*5][i] if k<15 else news[k-15]['slug'])
    return paths[i]+'/'+name+'.html'
def url(i,k):
    return base+quote(path(i,k).removesuffix('index.html'))
urls=[]
for i,lang in enumerate(langs):
    c=[row[i] for row in copy]
    street='11, rue Habib Thamer'
    address=f'{street}, {c[11]}' if i!=2 else f'{c[11]}，{street}'
    t=c[:5]+[r[i] for r in rows[1::5]]+[n[lang][0] for n in news]
    for k,title in enumerate(t):
        dest=out/path(i,k)
        dest.parent.mkdir(exist_ok=True)
        pre='' if i==k==0 else '../'
        def link(j,label='',cls=''):
            if j==4:
                return f'<a class="{cls}" href="#contact">'+(label or t[j])+'</a>'
            return f'<a class="{cls}" href="{pre}{path(i,j)}">'+(label or t[j])+'</a>'
        def btn(j=4):return link(j,c[9] if j==4 else t[j],'btn')
        nav=''.join(link(j) for j in range(1,5))
        switch=''.join(f'<a lang="{langs[j]}" href="{pre}{path(j,k)}" '+('aria-current="page"' if i==j else '')+'>'+s+'</a>' for j,s in enumerate(['FR','EN','中文']))
        def practice_link(j):
            title_html=f'<em>{j-4:02}</em>{t[j]}'
            if k!=0:
                return link(j,title_html,'row')
            start=(j-5)*5
            scope,example=rows[start+2][i],rows[start+3][i]
            return (f'<a class="row practice" href="{pre}{path(i,j)}" style="order:{j-4}">'
                    f'<span class="practice-title">{title_html}</span>'
                    f'<span class="practice-panel"><span class="practice-preview">'
                    f'<strong>{scope}</strong>{example}</span></span></a>')
        if k==0:
            columns=['<div class="practice-column">'+''.join(practice_link(j) for j in range(start,15,2))+'</div>' for start in (5,6)]
            grid='<div class="grid practices">'+''.join(columns)+'</div>'
        else:
            grid='<div class="grid">'+''.join(practice_link(j) for j in range(5,15))+'</div>'
        def icon(shape):
            return f'<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{shape}</svg>'
        pin=icon('<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.8"/>')
        mail=icon('<rect x="2" y="4.5" width="20" height="15" rx="2"/><path d="m3 6 9 7 9-7"/>')
        handset='<path d="M5 3h3l2 5-2.4 2.4a15 15 0 0 0 6 6L16 14l5 2v3a2 2 0 0 1-2 2A18 18 0 0 1 3 5a2 2 0 0 1 2-2Z"/>'
        phone=icon(handset)
        chat=icon('<path d="M3.5 17A10 10 0 1 1 7 20.6L2 22Z"/><g transform="translate(5.4 5.4) scale(.55)" stroke-width="2.4">'+handset+'</g>')
        contacts=f"""<address class="contact-list">
          <span>{pin}<span>{address}</span></span>
          <a href="mailto:contact@barbouchavocats.com">{mail}<span>contact@barbouchavocats.com</span></a>
          <a href="tel:+21696466606">{phone}<span>+216 96 466 606</span></a>
          <a href="https://wa.me/21629321652">{chat}<span>WhatsApp +216 29 321 652</span></a>
        </address>"""
        brand=f"""<a class="brand" translate="no" href="{pre}{path(i,0)}"><img src="{pre}bee.webp" alt=""><span>BARBOUCH<small>{['CABINET D’AVOCATS','LAW FIRM','律师事务所'][i]}</small></span></a>"""
        explore,reach,top=[('Explorer','Nous joindre','Haut de page'),('Explore','Get in touch','Back to top'),('网站导航','联系我们','返回顶部')][i]
        contact_title='h1' if k==4 else 'h2'
        contact=f"""<section class="contact-layout" id="contact" tabindex="-1" aria-labelledby="contact-title">
          <div><{contact_title} id="contact-title">{c[9]}</{contact_title}><p>{c[10]}</p><aside>{contacts}</aside></div>
          {enquiry(i)}
        </section>"""
        footer=f"""<footer>
          <div class="foot-intro"><p>{c[5]}</p><a class="foot-action" href="mailto:contact@barbouchavocats.com">{['Écrire au cabinet','Email the firm','发送邮件'][i]}</a></div>
          <div class="foot-columns">
            <div>{brand}</div>
            <div><h2>{explore}</h2>{''.join(link(j) for j in range(1,4))}</div>
            <div><h2>{reach}</h2>{contacts}</div>
          </div>
          <div class="foot-base"><span>© BARBOUCH</span><div class="langs">{switch}</div>
            <button type="button" onclick="window.scrollTo(0,0)">{top}</button></div>
        </footer>"""
        desc=c[8]
        body=''
        if k==0:
            body=f'<div class="hero"><div><span class="tag">{c[7]}</span><h1>{c[5]}</h1><p>{desc}</p>{btn()}</div><img src="gallery.webp" alt="{c[15]}"></div><section><h2>{c[17]}</h2>{grid}</section>'.replace('src="gallery','src="'+pre+'gallery')
            body+=firm(i,pre,home=True)
        else:
            if k==1:
                desc=c[6]
                body=firm(i,pre)+'<article><p>'+desc+'</p></article>'+btn(2)
            if k==2:
                desc=', '.join(t[5:15])
                body=grid
            if k==3:
                desc=c[12]
                body=f'<p>{desc}</p>'+''.join(link(j,t[j],'row') for j in range(15,len(t)))
                if not news and not base:body+=f'<aside>{c[14]}<h3>{c[13]}</h3></aside>'
            if k==4:
                desc=c[10]
                body=''
            if 5<=k<15:
                a,b,d=[r[i] for r in rows[(k-5)*5+2:(k-5)*5+5]]
                desc=a+'. '+b
                focus,detail=[r[i] for r in services[(k-5)*2:(k-4)*2]]
                body=f'<article class="service"><h2>{a}</h2><p>{b}</p><h2>{focus}</h2><p>{detail}</p></article><aside><strong>{c[16]}</strong><p>{d}</p></aside>'+btn()
            if k>=15:
                n=news[k-15]
                desc=n[lang][1]
                draft=['Brouillon','Draft','草稿'][i] if not n['approved'] else ''
                body='<article>'+''.join('<'+tag+'>'+escape(x)+'</'+tag+'>' for tag,x in zip(['p','h3','p','h3','p','p']  + ['p']*len(n[lang]) if n.get('note') else ['p']*len(n[lang]),n[lang][1:]))+'</article>'
                body+=f'<aside><a href="{escape(n["source"])}">JORT · {n["date"]}</a>'
                if n.get('note'):
                    label=['Note commune','Tax circular','税务通函'][i]
                    body+=f' · <a href="{escape(n["note"])}">{label} 12/2024</a>'
                body+='</aside>'
                if n.get('published'):
                    body=f'<time datetime="{escape(n["published"])}">{escape(n["dates"][i])}</time>'+body
                    body=body.replace('JORT · '+n['date'],escape(n['references'][i]))
                body+=link(4,escape(n['contact'][i]),'btn') if n.get('contact') else btn()
                

            if k>=15 and draft: title=draft+' · '+title
            if k!=4:body='<section><span class="tag">'+(link(3) if k>=15 else link(2) if 5<=k<15 else link(0,c[7]))+'</span><h1>'+escape(title)+'</h1>'+body+'</section>'
        seo='<meta name="robots" content="noindex,nofollow">'
        if base:
            urls.append(url(i,k))
            seo=f'<link rel="canonical" href="{url(i,k)}">'+''.join(f'<link rel="alternate" hreflang="{l}" href="{url(j%3,k)}">' for j,l in enumerate(langs+['x-default']))
        data={'@context':'https://schema.org','@type':'LegalService','name':'BARBOUCH','areaServed':'TN','telephone':'+21696466606','email':'contact@barbouchavocats.com','address':{'@type':'PostalAddress','streetAddress':street,'addressLocality':'Bizerte','addressCountry':'TN'}}
        contact_script=f'<script src="{pre}contact.js" defer></script>'
        heading=escape((title+' · ' if k else '')+'BARBOUCH | '+c[7])
        dest.write_text(f'''<!doctype html><html lang="{lang}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{heading}</title><meta name="description" content="{escape(desc[:190])}">{seo}<link rel="stylesheet" href="{pre}style.css"><link rel="icon" href="{pre}bee.webp"><script type="application/ld+json">{json.dumps(data)}</script>
<body><svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<filter id="bee-background" color-interpolation-filters="sRGB" x="0" y="0" width="100%" height="100%">
<feColorMatrix type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  6 0 0 0 -0.7" result="mark"/>
<feFlood flood-color="#1E414D" result="petrol"/>
<feComposite in="mark" in2="petrol" operator="over"/>
</filter></defs></svg><header>{brand}<nav>{nav}</nav><div class="langs">{switch}</div></header><main>{body}{contact}</main>{footer}{contact_script}</html>''')
(out/'robots.txt').write_text('User-agent: *\n'+('Allow: /\nSitemap: '+base+'sitemap.xml' if base else 'Disallow: /'))
if base:(out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc></url>' for u in urls)+'</urlset>')
