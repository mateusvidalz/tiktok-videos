import re,sys
d='/root/films/vida-de-jesus/'
s=open(d+'film_section.js',encoding='utf-8').read()
L=open(d+'film.html',encoding='utf-8').read().split('\n')
i0=next(i for i,l in enumerate(L) if l.startswith('// ============================== FILM'))
i1=next(i for i,l in enumerate(L) if l.startswith('// ============================== HELPERS (picture)'))
t='\n'.join(L[:i0]+s.rstrip('\n').split('\n')+['']+L[i1:])
old="  grain(g, S, LOOK.grainHold > 1 ? Math.floor(frame / LOOK.grainHold) : frame, LOOK.grain);\n};"
if "typeof overlay" not in t: t=t.replace(old,"  if (typeof overlay === 'function') overlay(g, t, S);   // film hook: brand, words and cover over the look pass\n"+old)
open(d+'film_base.html','w',encoding='utf-8').write(t)
for st in ['realismo','livro-pastel','aguada-nanquim','comercial-premium','colagem-papel']:
    open(d+f'film-{st}.html','w',encoding='utf-8').write(t.replace("const STYLE = '__STYLE__';",f"const STYLE = '{st}';"))
print('built')
