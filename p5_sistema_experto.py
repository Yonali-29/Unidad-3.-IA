# id, condiciones, conclusión, FC de regla, prioridad.
REGLAS=[
 ('R1',[('tipo','camino')],('familia','busqueda'),1.0,10),
 ('R2',[('tipo','asignacion')],('familia','restricciones'),1.0,10),
 ('R3',[('tipo','optimizacion')],('familia','optimizacion'),1.0,10),
 ('R4',[('tipo','juego')],('familia','adversaria'),1.0,10),
 ('R5',[('familia','busqueda'),('heuristica','si')],('tecnica','A* con heurística admisible'),.9,5),
 ('R6',[('familia','busqueda'),('heuristica','no'),('costos_iguales','si')],('tecnica','BFS'),.95,5),
 ('R7',[('familia','busqueda'),('heuristica','no'),('costos_iguales','no')],('tecnica','Costo uniforme'),.95,5),
 ('R8',[('familia','restricciones')],('tecnica','CSP con backtracking'),.95,5),
 ('R9',[('familia','restricciones'),('tamano','grande')],('tecnica','CSP con MRV y comprobación hacia adelante'),.9,5),
 ('R10',[('familia','optimizacion'),('espacio','continuo')],('tecnica','Búsqueda local (ascenso de colina)'),.85,5),
 ('R11',[('familia','optimizacion'),('espacio','continuo'),('tamano','grande')],('tecnica','Recocido simulado'),.9,5),
 ('R12',[('familia','optimizacion'),('espacio','discreto')],('tecnica','Recocido simulado'),.85,5),
 ('R13',[('familia','adversaria'),('tamano','pequeno')],('tecnica','Minimax'),.95,5),
 ('R14',[('familia','adversaria'),('tamano','grande')],('tecnica','Minimax con poda alfa-beta'),.95,5),
 ('R15',[('familia','busqueda'),('heuristica','si'),('costos_iguales','no')],('tecnica','A* con heurística admisible'),.5,5),
]
PREGUNTAS={'tipo':('¿Qué tipo de problema es?',['camino','asignacion','optimizacion','juego']),
'heuristica':('¿Tienes una estimación de la distancia a la meta?',['si','no']),
'costos_iguales':('¿Todos los movimientos tienen el mismo costo?',['si','no']),
 'tamano':('¿Qué tamaño tiene el problema?',['pequeno','grande']),
 'espacio':('¿El espacio de soluciones es discreto o continuo?',['discreto','continuo'])}

def combinar(fc1,fc2): return fc1+fc2*(1-fc1)

class SistemaExperto:
    def __init__(self,preguntar):
        self.mt={}; self.traza={}; self.disparadas=set(); self.preguntar=preguntar; self.preguntados=set()
    def valor(self,atr,val):
        if atr in PREGUNTAS and atr not in self.preguntados:
            respuesta=self.preguntar(atr)
            if respuesta not in PREGUNTAS[atr][1]: raise ValueError('Respuesta inválida')
            self.mt[(atr,respuesta)]=1.0; self.preguntados.add(atr)
        return self.mt.get((atr,val),0.0)
    def agenda(self):
        candidatas=[]
        # Solo se evalúa un nivel de prioridad a la vez.
        for prioridad in sorted({r[4] for r in REGLAS},reverse=True):
            for ident,cond,con,fc,p in REGLAS:
                if ident in self.disparadas or p!=prioridad: continue
                valores=[]
                for a,v in cond:
                    f=self.valor(a,v)
                    if f==0: break
                    valores.append(f)
                else: candidatas.append((ident,cond,con,fc*min(valores),p))
            if candidatas: break
        return sorted(candidatas,key=lambda r:(-r[4],-r[3],int(r[0][1:])))
    def ejecutar(self):
        while True:
            a=self.agenda()
            if not a: break
            ident,cond,con,fc,p=a[0]; self.disparadas.add(ident)
            self.mt[con]=combinar(self.mt.get(con,0),fc)
            self.traza.setdefault(con,[]).append((ident,cond,fc))
            print(f'Disparo {ident}: {con[0]}={con[1]} (FC={self.mt[con]:.2f})')
        return sorted([(v,fc) for (a,v),fc in self.mt.items() if a=='tecnica'],key=lambda x:(-x[1],x[0]))
    def como(self,hecho):
        for ident,cond,fc in self.traza.get(hecho,[]):
            print(f'  {ident}: '+', '.join(f'{a}={v}' for a,v in cond)+f' -> FC {fc:.2f}')
            for c in cond:
                if c in self.traza: self.como(c)

def interfaz(atr):
    texto,opciones=PREGUNTAS[atr]
    while True:
        r=input(f'{texto} {opciones}: ').strip().lower()
        if r in opciones: return r
        print('Elige una opción válida.')

def ejecutar_caso(preguntar):
    se=SistemaExperto(preguntar)
    for tecnica,fc in se.ejecutar():
        print(f'Recomendación: {tecnica} (FC={fc:.2f})')
        se.como(('tecnica',tecnica))
    return se

CASOS=[('Rutas de reparto',{'tipo':'camino','heuristica':'si','costos_iguales':'no'}),('Horario de laboratorios',{'tipo':'asignacion','tamano':'grande'}),('Ajustar 12 parámetros',{'tipo':'optimizacion','espacio':'continuo','tamano':'grande'}),('Gato',{'tipo':'juego','tamano':'pequeno'}),('Laberinto sin heurística',{'tipo':'camino','heuristica':'no','costos_iguales':'si'})]
if __name__=='__main__':
    import sys
    if '--demo' in sys.argv:
        for nombre,datos in CASOS:
            print('\nCASO:',nombre)
            def responder(a):
                print(PREGUNTAS[a][0],datos[a]); return datos[a]
            ejecutar_caso(responder)
    else: ejecutar_caso(interfaz)
