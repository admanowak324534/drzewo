#!/usr/bin/env python3
"""Strona rodzinna: rozpakuj / wytnij / wpis / zbuduj / wyslij.  Opis w CLAUDE.md.
Login i haslo tylko ze zmiennych DRZEWO_LOGIN i DRZEWO_HASLO (nigdy w repozytorium)."""
import base64,gzip,hashlib,html,json,os,re,subprocess,sys
from datetime import date
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
R=Path(__file__).resolve().parent.parent; P=R/'praca'; S=P/'skany'
ITER=1_000_000
def klucz():
    l,h=os.environ.get('DRZEWO_LOGIN'),os.environ.get('DRZEWO_HASLO')
    if not l or not h: sys.exit('Ustaw DRZEWO_LOGIN i DRZEWO_HASLO (zapytaj wlasciciela).')
    f=R/'sol.txt'
    if not f.exists(): f.write_text(os.urandom(16).hex())
    return hashlib.pbkdf2_hmac('sha256',(l.strip().lower()+'\n'+h.strip()).encode(),bytes.fromhex(f.read_text()),ITER,32)
def szyfruj(k,dane,plik):
    n=os.urandom(12); (R/plik).write_bytes(n+AESGCM(k).encrypt(n,gzip.compress(dane,9,mtime=0),None))
def odszyfruj(k,plik):
    b=(R/plik).read_bytes(); return gzip.decompress(AESGCM(k).decrypt(b[:12],b[12:],None))
def czytaj(n,d): f=P/n; return json.loads(f.read_text()) if f.exists() else d
def md2html(t):
    import markdown
    h=markdown.markdown(t,extensions=['tables','sane_lists'])
    return h.replace('<table>','<div class="tb"><table>').replace('</table>','</table></div>').replace('<a href="http','<a target="_blank" rel="noopener" href="http')
ST={'M':'potwierdzone metryką','I':'tylko indeks','R':'od rodziny','P':'prawdopodobne','T':'tylko trop','Z':'potwierdzone w źródle'}
def cele(t): return md2html(t).replace('h3>','h2>').replace('<ul>','<ul class="cel">').replace('<li>[x] ','<li class="ok">').replace('<li>[ ] ','<li>')
def rozpakuj():
    k=klucz(); S.mkdir(parents=True,exist_ok=True)
    (P/'baza.html').write_bytes(odszyfruj(k,'baza.enc'))
    for n,v in json.loads(odszyfruj(k,'zmiany.enc'))['zrodla'].items():
        (P/n).write_bytes(base64.b64decode(v)) if n.startswith('skany/') else (P/n).write_text(v)
    print('Rozpakowano do praca/')
def zbuduj():
    k=klucz(); RODZ=czytaj('rodziny.json',{}); W=czytaj('wpisy.json',[]); H={f:'' for f in RODZ}; M=[]; N=''
    for nr,w in enumerate(W):
        r_=w['rodzina']; assert r_ in RODZ, 'rodzina: '+' / '.join(RODZ); id_=f'w{len(W)-nr}'
        if nr<6: N+=f'<li data-r="{r_}"><a href="#{id_}"><b>{RODZ[r_]}</b><span>{html.escape(w["tytul"])}</span></a></li>'
        assert w['skany'], 'Wpis bez skanu: '+w['tytul']
        fig=''
        for s in w['skany']:
            rodz=s['url']=='rodzina'; assert rodz or s['url'].startswith('http'), 'Brak linku: '+w['tytul']
            b=base64.b64encode((S/s['plik']).read_bytes()).decode(); u=html.escape(s['url']); p=html.escape(s['podpis'])
            fig+=f'<figure class="fr"><img loading="lazy" style="width:auto;max-width:100%" src="data:image/jpeg;base64,{b}" alt="{p}"><figcaption>{p}. Źródło: rodzina</figcaption></figure>' if rodz else f'<figure><a href="{u}" target="_blank" rel="noopener"><img loading="lazy" src="data:image/jpeg;base64,{b}" alt="{p}"></a><figcaption>{p}. <a href="{u}" target="_blank" rel="noopener">{"Zobacz w księdze" if "metryki." in u else "Zobacz źródło"}</a></figcaption></figure>'
        os_=''.join(f'<button data-o="{o}">Karta osoby: {html.escape(n)}</button>' for o,n in w.get('osoby',{}).items())
        c={'I':'T','Z':'M'}.get(w['status'],w['status'])
        H[r_]+=(f'<article class="wp" id="{id_}"><span class="dt2">{w["data"]}</span><h3>{html.escape(w["tytul"])}</h3><span class="pl {c}">{ST[w["status"]]}</span>{md2html(w["tekst"])}{fig}<div class="kr">{os_}</div></article>')
        if not w.get('w_raporcie'):
            M.append(f'### {w["tytul"]} ({w["data"]}, {w["status"]})\n\n{w["tekst"]}\n\n'+'\n'.join((f'- {s["podpis"]} (zdjęcie od rodziny, na stronie)' if s["url"]=="rodzina" else f'- [{s["podpis"]}]({s["url"]})') for s in w['skany']))
    md=(P/'raport.md').read_text(); md=md.replace('<!--@WPISY-->','## Najnowsze ustalenia\n\n'+'\n\n'.join(M) if M else '')
    ce=(P/'cele.md').read_text() if (P/'cele.md').exists() else ''; md=md.replace('<!--@CELE-->',ce)
    zr={n:(P/n).read_text() for n in ('raport.md','cele.md','wpisy.json','osoby.json','latki.json','zakladki.html','rodzina.json','rodziny.json') if (P/n).exists()}
    for w in W:
        for s in w['skany']: zr['skany/'+s['plik']]=base64.b64encode((S/s['plik']).read_bytes()).decode()
    z={'zrodla':zr,'latki':czytaj('latki.json',[]),'wstaw':{
      '<!--@RODZINA-->':(P/'zakladki.html').read_text().replace('/*@DANE*/',json.dumps(czytaj('rodzina.json',{}),ensure_ascii=False)),
      **{f'<!--@W_{f}-->':h for f,h in H.items()},'<!--@NOWE-->':N,'<!--@WPISY-->':H[next(iter(RODZ))],'<!--@CELE-->':cele(ce),'<!--@RAPORT-->':md2html(md).replace('<li>[x] ','<li>✓ ').replace('<li>[ ] ','<li>☐ '),'@@MD@@':base64.b64encode(md.encode()).decode(),
      '/*@OSOBY*/':'for(const [i,p] of Object.entries('+json.dumps(czytaj('osoby.json',{}),ensure_ascii=False).replace('</','<\\/')+')){const o=O[i]||(O[i]={e:[],k:[],f:[]});for(const q in p){if(q[0]==="+"){const c=q.slice(1);o[c]=(o[c]||[]).concat(p[q])}else o[q]=p[q]}}',
      '@@DATA@@':date.today().strftime('%d.%m.%Y')}}
    baza=(P/'baza.html').read_text()
    for a,b in z['latki']: assert baza.count(a)==1, f'Łatka pasuje {baza.count(a)} razy: {a[:60]}'
    szyfruj(k,json.dumps(z,ensure_ascii=False).encode(),'zmiany.enc')
    h=hashlib.sha256(baza.encode()).hexdigest(); f=P/'.baza'
    if not (R/'baza.enc').exists() or odszyfruj(k,'baza.enc')!=baza.encode(): szyfruj(k,baza.encode(),'baza.enc')
    t=baza
    for a,b in z['latki']: t=t.replace(a,b)
    for a,b in z['wstaw'].items(): t=t.replace(a,b)
    (P/'podglad.html').write_text(t); (P/'Podsumowanie.md').write_text(md)
    print('OK, zmiany.enc:',(R/'zmiany.enc').stat().st_size//1024,'kB; wpisy:',len(W))
def wpis(plik):
    w=json.loads(Path(plik).read_text()); W=czytaj('wpisy.json',[])
    (P/'wpisy.json').write_text(json.dumps([w]+W,ensure_ascii=False,indent=1)); print('Dodano:',w['tytul'])
def wytnij(zrodlo,cel,x1,y1,x2,y2):
    from PIL import Image
    im=Image.open(zrodlo).convert('RGB').crop(tuple(map(int,(x1,y1,x2,y2)))); S.mkdir(parents=True,exist_ok=True); im.save(S/cel,quality=82); print(cel,im.size)
def wyslij(opis='Aktualizacja strony'):
    zbuduj(); g=lambda *a:subprocess.run(['git','-C',str(R),*a],check=True)
    g('add','-A'); g('commit','-q','-m',opis); g('push','-u','origin','HEAD:main')
if __name__=='__main__':
    c={'rozpakuj':rozpakuj,'zbuduj':zbuduj,'wpis':wpis,'wytnij':wytnij,'wyslij':wyslij}
    if len(sys.argv)<2 or sys.argv[1] not in c: sys.exit(__doc__)
    c[sys.argv[1]](*sys.argv[2:])
