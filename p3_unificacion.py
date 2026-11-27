import itertools

def es_var(t):
    return isinstance(t,str) and bool(t) and t[0].islower()

def sustituir(t,s):
    if es_var(t): return sustituir(s[t],s) if t in s else t
    if isinstance(t,tuple): return (t[0],*(sustituir(a,s) for a in t[1:]))
    return t

def ocurre(v,t,s):
    t=sustituir(t,s)
    return v==t or (isinstance(t,tuple) and any(ocurre(v,a,s) for a in t[1:]))

def unificar(x,y,s=None):
    s={} if s is None else dict(s)
    x,y=sustituir(x,s),sustituir(y,s)
    if x==y: return s
    if es_var(x):
        if ocurre(x,y,s): return None
        s[x]=y
    elif es_var(y):
        return unificar(y,x,s)
    elif isinstance(x,tuple) and isinstance(y,tuple) and len(x)==len(y) and x[0]==y[0]:
        for a,b in zip(x[1:],y[1:]):
            s=unificar(a,b,s)
            if s is None: return None
    else: return None
    return {v:sustituir(t,s) for v,t in s.items()}

REGLAS=[([('Americano','x'),('Arma','y'),('Vende','x','y','z'),('Hostil','z')],('Criminal','x')),
        ([('Misil','x'),('Posee','Nono','x')],('Vende','West','x','Nono')),
        ([('Misil','x')],('Arma','x')),
        ([('Enemigo','x','America')],('Hostil','x'))]
HECHOS={('Posee','Nono','M1'),('Misil','M1'),('Americano','West'),('Enemigo','Nono','America')}

def renombrar(regla,k):
    def ren(t):
        if es_var(t): return t+'_'+str(k)
        if isinstance(t,tuple): return (t[0],*(ren(a) for a in t[1:]))
        return t
    return [ren(p) for p in regla[0]],ren(regla[1])

def fmt(t):
    return t[0]+'('+', '.join(map(str,t[1:]))+')'

def fol_fc_ask(hechos,meta):
    hechos=set(hechos); ronda=0
    if any(unificar(meta,h) is not None for h in hechos): return True
    while True:
        ronda+=1; nuevos=set(); base=sorted(hechos)
        for k,regla in enumerate(REGLAS,1):
            prem,con=renombrar(regla,f'{ronda}_{k}')
            # Se usan los hechos al inicio de la ronda.
            opciones=[[h for h in base if h[0]==p[0]] for p in prem]
            for comb in itertools.product(*opciones):
                s={}
                for p,h in zip(prem,comb):
                    s=unificar(p,h,s)
                    if s is None: break
                if s is not None:
                    nuevo=sustituir(con,s)
                    if nuevo not in hechos and nuevo not in nuevos:
                        nuevos.add(nuevo)
                        print(f'Ronda {ronda}, R{k}: {fmt(nuevo)}')
        if any(unificar(meta,h) is not None for h in nuevos): return True
        if not nuevos: return False
        hechos |= nuevos

if __name__=='__main__':
    pruebas=[(('Conoce','Juan','x'),('Conoce','Juan','Juana')),
             (('Conoce','Juan','x'),('Conoce','y','Isabel')),
             (('Conoce','Juan','x'),('Conoce','y',('Madre','y'))),
             (('Conoce','Juan','x'),('Conoce','x','Isabel')),
             (('P','x'),('P',('F','x')))]
    for i,(a,b) in enumerate(pruebas,1): print(f'Prueba {i}: {unificar(a,b)}')
    print('¿Criminal(West)?',fol_fc_ask(HECHOS,('Criminal','West')))
