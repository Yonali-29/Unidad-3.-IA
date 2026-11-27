def neg(l):
    return l[1:] if l.startswith('~') else '~'+l

def resolver(ci,cj):
    res=set()
    for l in ci:
        if neg(l) in cj:
            r=(ci-{l}) | (cj-{neg(l)})
            if not any(neg(x) in r for x in r):
                res.add(frozenset(r))
    return res

def orden(c):
    return len(c),tuple(sorted(c))

def mostrar(c):
    return ' ∨ '.join(sorted(c)) if c else '□ (vacía)'

def pl_resolution(clausulas,meta_negada):
    C={frozenset(c) for c in clausulas+meta_negada}
    total=0
    while True:
        nuevas=set()
        lista=sorted(C,key=orden)
        for i,a in enumerate(lista):
            for b in lista[i+1:]:
                for r in sorted(resolver(a,b),key=orden):
                    if r in C or r in nuevas: continue
                    total+=1
                    print(f'{total}. ({mostrar(a)}) + ({mostrar(b)}) => {mostrar(r)}')
                    if not r:
                        print('Resolventes nuevos:',total)
                        return True
                    nuevas.add(r)
        if not nuevas:
            print('Resolventes nuevos:',total)
            return False
        C |= nuevas

if __name__=='__main__':
    casos=[('A',[{'~B11'},{'~B11','P12','P21'},{'~P12','B11'},{'~P21','B11'}],[{'P12'}]),
           ('B',[{'~P','Q'},{'~Q','R'},{'~R','S'},{'P'}],[{'~S'}]),
           ('C',[{'P','Q'},{'~P','R'}],[{'~R'}])]
    for nombre,kb,meta in casos:
        print('\nEJERCICIO',nombre)
        print('Consecuencia lógica:',pl_resolution(kb,meta))
