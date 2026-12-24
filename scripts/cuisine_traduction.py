import re,glob,sys,json
from pathlib import Path
R=Path(__file__).resolve().parent.parent/'cuisine'
def lire(p):
    h,*bl=re.split(r'^## +',p.read_text(encoding='utf-8-sig'),flags=re.M)
    d={k.strip():v.strip() for k,v in (l.split(':',1) for l in h.splitlines() if ':' in l)}
    return d,bl
def source(manga,n):
    """affiche les n prochaines fiches non traduites"""
    out=[]
    for p in sorted((R/manga).glob('*.txt')):
        if p.name.startswith('_') or (R/'en'/manga/p.name).exists(): continue
        d,bl=lire(p)
        t=[f'@@ {p.stem}']+[f'{k}: {d[k]}' for k in ('nom','en_clair','resume','litteral','autres_noms') if d.get(k)]
        if d.get('planches'):
            leg=[x.partition('|')[2].strip() for x in d['planches'].split(';') if x.strip()]
            t.append('legendes: '+' | '.join(re.sub(r' ?: p\.\d[\d, -]*$','',l) for l in leg))
        t+=['## '+b.strip() for b in bl if not b.startswith('Dans le manga')]
        out.append('\n'.join(t))
        if len(out)==n: break
    print('\n'.join(out))
def ecrire(manga,f):
    for bloc in re.split(r'^@@ ',Path(f).read_text(encoding='utf-8'),flags=re.M)[1:]:
        ident,corps=bloc.split('\n',1)
        src=R/manga/f'{ident.strip()}.txt'; assert src.exists(),ident
        d,_=lire(src)
        # les pages des légendes sont reprises de la fiche française
        m=re.search(r'^legendes: (.*)$',corps,re.M)
        if m and d.get('planches'):
            leg=[x.partition('|')[2].strip() for x in d['planches'].split(';') if x.strip()]
            new=[x.strip() for x in m.group(1).split('|')]
            if len(new)!=len(leg): print('LEGENDES',ident,len(new),len(leg))
            else:
                for i,l in enumerate(leg):
                    g=re.search(r'p\.(\d[\d, -]*)$',l)
                    if g: new[i]+=f': p.{g.group(1)}'
                corps=corps[:m.start(1)]+' | '.join(new)+corps[m.end(1):]
        dest=R/'en'/manga/src.name; dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(corps.strip()+'\n',encoding='utf-8')
    fait=len(list((R/'en'/manga).glob('*.txt')))
    print(manga,'traduites :',fait,'/',len(list((R/manga).glob('*.txt'))))
def termes():
    ex=json.loads((R/'en/termes.json').read_text()) if (R/'en/termes.json').exists() else {}
    s=[]
    for f in glob.glob(str(R/'oishinbo/*.txt'))+glob.glob(str(R/'yakitate/*.txt')):
        d,_=lire(Path(f))
        for k in ('saveur','familles','etiquettes','pays','saison','conservation','type'):
            for x in d.get(k,'').split(','):
                if x.strip() and x.strip() not in ex and x.strip() not in s: s.append(x.strip())
    print(len(s)); print('|'.join(sorted(s)))
if __name__=='__main__':
    a=sys.argv
    {'source':lambda:source(a[2],int(a[3])),'ecrire':lambda:ecrire(a[2],a[3]),'termes':termes}[a[1]]()
