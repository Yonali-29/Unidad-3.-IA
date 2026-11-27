import itertools
SIMB = ['P11','P12','P21','P22','P31','B11','B21']
def iff(a,b):
    return a == b

def KB(m):
    # Reglas R1 a R5 del manual.
    return (not m['P11'] and iff(m['B11'],m['P12'] or m['P21'])
            and iff(m['B21'],m['P11'] or m['P22'] or m['P31'])
            and not m['B11'] and m['B21'])

def modelos():
    for vals in itertools.product([False,True], repeat=len(SIMB)):
        yield dict(zip(SIMB, vals))

def tt_entails(alfa):
    for m in modelos():
        if KB(m) and not alfa(m):
            return False
    return True

if __name__ == '__main__':
    mods = [m for m in modelos() if KB(m)]
    print(f'Modelos totales: {2**len(SIMB)} | modelos de la KB: {len(mods)}')
    for i,m in enumerate(mods,1):
        print(f'Modelo {i}:', ', '.join(f'{p}={int(m[p])}' for p in SIMB))
    consultas = [('¬P12',lambda m:not m['P12']),('P22',lambda m:m['P22']),
                 ('¬P22',lambda m:not m['P22']),('P22 ∨ P31',lambda m:m['P22'] or m['P31'])]
    for nombre,a in consultas:
        print(f'KB |= {nombre}: {tt_entails(a)}')
