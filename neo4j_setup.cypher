// Datos iniciales de ejemplo para NeuroSafe
// Ejecutar dentro de la base de datos "neurosafe" en Neo4j Browser.

MATCH (n) DETACH DELETE n;

CREATE (:Paciente {condicion: 'Falla_Renal'}),
       (:Paciente {condicion: 'Alergia'});

CREATE (hipertension:Evento {nombre: 'Hipertension_Intracraneal'}),
       (hipoxia:Evento {nombre: 'Hipoxia'}),
       (taquicardia:Evento {nombre: 'Taquicardia'}),
       (picAlta:Evento {nombre: 'PIC_ALTA'});

CREATE (manitol:Accion {nombre: 'Administrar_Manitol', tipo: 'farmacologica'}),
       (elevarCabeza:Accion {nombre: 'Elevar_cabecera_a_30_grados', tipo: 'soporte'}),
       (hiperventilacion:Accion {nombre: 'Optimizar_ventilacion_controlada', tipo: 'soporte'}),
       (oxigeno:Accion {nombre: 'Aumentar_aporte_de_oxigeno', tipo: 'soporte'}),
       (verificarVia:Accion {nombre: 'Verificar_via_aerea_y_saturacion', tipo: 'soporte'}),
       (betabloqueo:Accion {nombre: 'Evaluar_control_de_frecuencia', tipo: 'farmacologica'}),
       (monitorizar:Accion {nombre: 'Monitorizar_signos_vitales_y_notificar_equipo', tipo: 'seguridad'});

MATCH (e:Evento {nombre:'Hipertension_Intracraneal'}), (a:Accion {nombre:'Elevar_cabecera_a_30_grados'})
CREATE (e)-[:RECOMIENDA]->(a);
MATCH (e:Evento {nombre:'Hipertension_Intracraneal'}), (a:Accion {nombre:'Optimizar_ventilacion_controlada'})
CREATE (e)-[:RECOMIENDA]->(a);
MATCH (e:Evento {nombre:'Hipertension_Intracraneal'}), (a:Accion {nombre:'Administrar_Manitol'})
CREATE (e)-[:RECOMIENDA]->(a);
MATCH (a:Accion {nombre:'Administrar_Manitol'}), (p:Paciente {condicion:'Falla_Renal'})
CREATE (a)-[:CONTRAINDICADO_EN]->(p);

MATCH (e:Evento {nombre:'Hipoxia'}), (a:Accion {nombre:'Aumentar_aporte_de_oxigeno'})
CREATE (e)-[:RECOMIENDA]->(a);
MATCH (e:Evento {nombre:'Hipoxia'}), (a:Accion {nombre:'Verificar_via_aerea_y_saturacion'})
CREATE (e)-[:RECOMIENDA]->(a);

MATCH (e:Evento {nombre:'Taquicardia'}), (a:Accion {nombre:'Evaluar_control_de_frecuencia'})
CREATE (e)-[:RECOMIENDA]->(a);
MATCH (e:Evento {nombre:'Taquicardia'}), (a:Accion {nombre:'Monitorizar_signos_vitales_y_notificar_equipo'})
CREATE (e)-[:RECOMIENDA]->(a);

// Relacion usada por el orquestador de consola
MATCH (e:Evento {nombre:'PIC_ALTA'}), (a:Accion {nombre:'Elevar_cabecera_a_30_grados'})
CREATE (e)-[:DISPARA]->(a);
