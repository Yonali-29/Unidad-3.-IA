from pathlib import Path
from rdflib import Graph, Namespace, Literal, RDF, RDFS, OWL

EX = Namespace('http://tecnm.mx/icd#')
g = Graph()
g.bind('icd', EX)

# TBox: clases y propiedades de la ontología.
for c in ['Asignatura', 'AsignaturaBasica', 'AsignaturaEspecialidad',
          'Competencia', 'Docente', 'Unidad']:
    g.add((EX[c], RDF.type, OWL.Class))
for c in ['AsignaturaBasica', 'AsignaturaEspecialidad']:
    g.add((EX[c], RDFS.subClassOf, EX.Asignatura))
for p, dominio, rango in [('tienePrerrequisito', 'Asignatura', 'Asignatura'),
                          ('desarrolla', 'Asignatura', 'Competencia'),
                          ('imparte', 'Docente', 'Asignatura')]:
    g.add((EX[p], RDF.type, OWL.ObjectProperty))
    g.add((EX[p], RDFS.domain, EX[dominio]))
    g.add((EX[p], RDFS.range, EX[rango]))
g.add((EX.tienePrerrequisito, RDF.type, OWL.TransitiveProperty))
# Datos descriptivos de la retícula ICDA-2024-247.
for p in ['clave', 'semestre', 'creditos']:
    g.add((EX[p], RDF.type, OWL.DatatypeProperty))

# ABox: seis materias reales. "Basica" representa aquí el tronco común;
# la retícula no identifica los nombres de las materias de especialidad.
MATERIAS = [
    ('FundamentosProgramacion', 'Fundamentos de Programación', 'CDB-2408', 1, 5),
    ('ProgramacionOrientadaObjetos', 'Programación Orientada a Objetos', 'CDD-2421', 2, 5),
    ('EstructuraDatos', 'Estructura de Datos', 'CDD-2407', 3, 5),
    ('ProgramacionAvanzada', 'Programación Avanzada para Ciencia de Datos', 'CDC-2420', 4, 4),
    ('InteligenciaArtificial', 'Inteligencia Artificial', 'CDC-2411', 5, 4),
    ('AprendizajeAutomatico', 'Aprendizaje Automático', 'CDF-2402', 6, 5),
]
for id_, nombre, clave, semestre, creditos in MATERIAS:
    a = EX[id_]
    g.add((a, RDF.type, EX.AsignaturaBasica))
    g.add((a, RDFS.label, Literal(nombre, lang='es')))
    g.add((a, EX.clave, Literal(clave)))
    g.add((a, EX.semestre, Literal(semestre)))
    g.add((a, EX.creditos, Literal(creditos)))

# Relaciones didácticas propuestas, NO prerrequisitos oficiales.
# La imagen muestra el orden de semestres, no la seriación obligatoria.
for a, b in [('AprendizajeAutomatico', 'InteligenciaArtificial'),
             ('InteligenciaArtificial', 'ProgramacionAvanzada'),
             ('ProgramacionAvanzada', 'EstructuraDatos'),
             ('EstructuraDatos', 'ProgramacionOrientadaObjetos'),
             ('ProgramacionOrientadaObjetos', 'FundamentosProgramacion')]:
    g.add((EX[a], EX.tienePrerrequisito, EX[b]))
# Competencias propuestas para el ejercicio, no transcritas de un temario.
for a, c in [('FundamentosProgramacion', 'Programacion'),
             ('ProgramacionOrientadaObjetos', 'Programacion'),
             ('EstructuraDatos', 'Programacion'),
             ('ProgramacionAvanzada', 'Programacion'),
             ('InteligenciaArtificial', 'Razonamiento'),
             ('AprendizajeAutomatico', 'Modelado')]:
    g.add((EX[a], EX.desarrolla, EX[c]))
# Docente identificado en el manual de prácticas de IA.
# No se declara su tipo para comprobar la inferencia por dominio.
g.add((EX.JoseIsraelCamperoDominguez, EX.imparte, EX.InteligenciaArtificial))
g.add((EX.JoseIsraelCamperoDominguez, RDFS.label,
       Literal('José Israel Campero Domínguez', lang='es')))


def materializar(g):
    """Aplica cuatro reglas hasta que no queden tripletas nuevas."""
    inicio = len(g)
    while True:
        nuevas = set()
        # rdfs9: pertenencia a una subclase implica pertenencia a su superclase.
        for c, _, sup in g.triples((None, RDFS.subClassOf, None)):
            for x in g.subjects(RDF.type, c):
                nuevas.add((x, RDF.type, sup))
        # rdfs2: dominio de una propiedad.
        for p, _, d in g.triples((None, RDFS.domain, None)):
            for s, o in g.subject_objects(p):
                nuevas.add((s, RDF.type, d))
        # rdfs3: rango de una propiedad.
        for p, _, r in g.triples((None, RDFS.range, None)):
            for s, o in g.subject_objects(p):
                nuevas.add((o, RDF.type, r))
        # Transitividad: si A requiere B y B requiere C, A requiere C.
        for p in g.subjects(RDF.type, OWL.TransitiveProperty):
            for a, b in g.subject_objects(p):
                for c in g.objects(b, p):
                    nuevas.add((a, p, c))
        nuevas -= set(g)
        if not nuevas:
            return len(g) - inicio
        for t in nuevas:
            g.add(t)


PREFIX = 'PREFIX icd: <http://tecnm.mx/icd#>\n'
# Se reemplaza AprendizajeProfundo por AprendizajeAutomatico: materia de la retícula.
Q_PRE = 'SELECT ?pre WHERE { icd:AprendizajeAutomatico icd:tienePrerrequisito ?pre } ORDER BY ?pre'
Q_TIPO = 'SELECT ?x WHERE { ?x a icd:Docente } ORDER BY ?x'
Q_ASIG = 'SELECT (COUNT(DISTINCT ?a) AS ?n) WHERE { ?a a icd:Asignatura }'
Q_EXTRA = 'SELECT ?a WHERE { ?a icd:desarrolla icd:Programacion } ORDER BY ?a'


def consultas():
    for nombre, q in [('Prerrequisitos de Aprendizaje Automatico', Q_PRE),
                      ('Docentes', Q_TIPO), ('Asignaturas', Q_ASIG),
                      ('Competencia Programacion', Q_EXTRA)]:
        valores = [tuple(str(v).replace(str(EX), '') for v in r)
                   for r in g.query(PREFIX + q)]
        print(nombre + ':', valores)


if __name__ == '__main__':
    carpeta = Path(__file__).resolve().parent
    g.serialize(carpeta / 'reticula_explicita.ttl', format='turtle')
    print('ANTES'); consultas()
    print('\nTripletas inferidas:', materializar(g))
    print('\nDESPUES'); consultas()
    g.serialize(carpeta / 'reticula_icd.ttl', format='turtle')
    print('\nArchivos generados: reticula_explicita.ttl y reticula_icd.ttl')
