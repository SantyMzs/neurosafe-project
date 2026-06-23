import streamlit as st
import pandas as pd
import redis
import time
import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

# --- 1. CONFIGURACIÓN Y ESTILOS (TU DISEÑO ORIGINAL) ---
st.set_page_config(page_title="NeuroSafe - Dashboard Quirúrgico", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .stMetric { background-color: #1e2130; padding: 10px; border-radius: 5px; }
    hr { margin-top: 1rem; margin-bottom: 1rem; border-top: 1px solid #31333f; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. INICIALIZACIÓN DE MEMORIA (Session State) ---
if 'cirugia_activa' not in st.session_state:
    st.session_state.cirugia_activa = True
if 'vencimiento_alertas' not in st.session_state:
    st.session_state.vencimiento_alertas = {'neuro': 0, 'respiratorio': 0, 'cardiaco': 0}
if 'log_final' not in st.session_state:
    st.session_state.log_final = set() # Aquí guardamos qué crisis pasaron para el final

# --- 3. CONEXIONES ---
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', '6379'))
NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', 'tu_password')
NEO4J_DATABASE = os.getenv('NEO4J_DATABASE', 'neurosafe')

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def obtener_recomendacion_neo4j(evento, condicion_paciente):
    try:
        with driver.session(database=NEO4J_DATABASE) as session:
            query = """
            MATCH (e:Evento {nombre: $evento})-[:RECOMIENDA]->(a:Accion)
            WHERE NOT (a)-[:CONTRAINDICADO_EN]->(:Paciente {condicion: $condicion})
            RETURN a.nombre as recomendacion
            """
            result = session.run(query, evento=evento, condicion=condicion_paciente)
            return [record["recomendacion"].replace("_", " ") for record in result]
    except: return []

# --- 4. BARRA LATERAL ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2491/2491321.png", width=80)
    st.header("🧠 Red NeuroSafe")
    
    # EL BOTÓN QUE PEDISTE
    if st.session_state.cirugia_activa:
        if st.button("🔴 FINALIZAR CIRUGÍA", use_container_width=True):
            st.session_state.cirugia_activa = False
            st.rerun()
    else:
        if st.button("🔄 REINICIAR MONITOREO", use_container_width=True):
            st.session_state.cirugia_activa = True
            st.session_state.log_final = set()
            st.rerun()

    st.markdown("---")
    st.subheader("Entidad: Paciente")
    st.write("**Nombre:** Ammy Kim")
    st.info("**Historial:** Falla Renal, Alergia")

# --- 5. LÓGICA DE PANTALLA ---

if st.session_state.cirugia_activa:
    # --- MODO MONITOREO (TODO TU CÓDIGO ORIGINAL AQUÍ) ---
    st.title("🖥️ Dashboard de Monitoreo Quirúrgico Inteligente")
    st.markdown("---")

    st.markdown("### 🔴 Monitor Hemodinámico Cerebral")
    col1, col2, col3 = st.columns(3)
    ph_pic, ph_pam, ph_ppc = col1.empty(), col2.empty(), col3.empty()

    st.markdown("### 🟢 Telemetría General")
    col4, col5, col6 = st.columns(3)
    ph_spo2, ph_ecg, ph_eeg = col4.empty(), col5.empty(), col6.empty()

    st.markdown("---")
    st.markdown("### 🔍 Servicio de Recomendación Clínica (Cerebro Neo4j)")
    ph_alertas = st.empty()

    while st.session_state.cirugia_activa:
        sensores = r.hgetall('paciente:ammy:sensores')
        if not sensores:
            time.sleep(1); continue

        # Datos
        pic_val = float(sensores.get('PIC', 0))
        pam_val = float(sensores.get('PAM', 0))
        spo2_val = float(sensores.get('SpO2', 0))
        ecg_val = float(sensores.get('ECG', 0))
        eeg_val = float(sensores.get('EEG', 0))
        ppc_val = pam_val - pic_val

        # Historial para gráficas
        def get_hist(key):
            h = r.lrange(f'paciente:ammy:hist_{key}', 0, 49)
            return [float(x) for x in h][::-1] if h else [0]*50

        h_pic, h_pam = get_hist('pic'), get_hist('pam')
        h_ppc = [pam - pic for pam, pic in zip(h_pam, h_pic)]
        h_spo2, h_ecg, h_eeg = get_hist('spo2'), get_hist('ecg'), get_hist('eeg')

        # Renderizado (Igual al original que te gustaba)
        with ph_pic.container():
            st.metric("PIC (Intracraneal)", f"{pic_val} mmHg")
            st.line_chart(h_pic, height=150)
        with ph_pam.container():
            st.metric("PAM (Arterial Media)", f"{pam_val} mmHg")
            st.line_chart(h_pam, height=150)
        with ph_ppc.container():
            st.metric("PPC (Perfusión)", f"{ppc_val:.1f} mmHg")
            st.line_chart(h_ppc, height=150)
        with ph_spo2.container():
            st.metric("SpO2 (Oxígeno)", f"{spo2_val} %")
            st.line_chart(h_spo2, height=120)
        with ph_ecg.container():
            st.metric("ECG (Frecuencia)", f"{ecg_val} lpm")
            st.line_chart(h_ecg, height=120)
        with ph_eeg.container():
            st.metric("EEG (Cerebral)", f"{eeg_val} Hz")
            st.line_chart(h_eeg, height=120)

        # Alertas con Memoria de 15 segundos
        tiempo_actual = time.time()
        
        # 1. DETECCIÓN Y ACTUALIZACIÓN DE CRONÓMETROS
        if ppc_val < 60: 
            st.session_state.vencimiento_alertas['neuro'] = tiempo_actual + 15
            st.session_state.log_final.add("Crisis de Perfusión Cerebral (PPC Baja)")
            
        if spo2_val < 92: 
            st.session_state.vencimiento_alertas['respiratorio'] = tiempo_actual + 15
            st.session_state.log_final.add("Crisis de Hipoxia (SpO2 Baja)")
            
        if ecg_val > 120: 
            st.session_state.vencimiento_alertas['cardiaco'] = tiempo_actual + 15
            st.session_state.log_final.add("Crisis de Taquicardia (ECG Alto)")

        # 2. RENDERIZADO DE ALERTAS EN PANTALLA
        ph_alertas.empty()
        with ph_alertas.container():
            visible = False
            
            # --- BLOQUE 1: NEUROLÓGICO ---
            if tiempo_actual < st.session_state.vencimiento_alertas['neuro']:
                visible = True
                st.error(f"🚨 CRISIS DETECTADA: Isquemia Cerebral Activa (PPC: {ppc_val:.1f})")
                recoms = obtener_recomendacion_neo4j("Hipertension_Intracraneal", "Falla_Renal")
                c1, c2 = st.columns(2)
                c1.warning("⚠️ Acción Bloqueada: Administrar Manitol (Por Falla Renal)")
                c2.success("✅ Sugerencias Seguras:\n" + ("\n".join([f"- {r}" for r in recoms]) if recoms else "Consultar protocolo"))
                st.markdown("---")

            # --- BLOQUE 2: RESPIRATORIO ---
            if tiempo_actual < st.session_state.vencimiento_alertas['respiratorio']:
                visible = True
                st.error(f"🚨 CRISIS RESPIRATORIA: Hipoxia detectada (SpO2: {spo2_val}%)")
                # Consultamos a Neo4j usando la condición 'Alergia'
                recoms_resp = obtener_recomendacion_neo4j("Hipoxia", "Alergia")
                c1, c2 = st.columns(2)
                c1.warning("⚠️ Acción Bloqueada: Sedantes con Excipientes (Riesgo Alergia)")
                c2.success("✅ Sugerencias Seguras:\n" + ("\n".join([f"- {r}" for r in recoms_resp]) if recoms_resp else "Consultar protocolo"))
                st.markdown("---")

            # --- BLOQUE 3: CARDÍACO ---
            if tiempo_actual < st.session_state.vencimiento_alertas['cardiaco']:
                visible = True
                st.error(f"🚨 CRISIS CARDÍACA: Taquicardia Intraoperatoria ({ecg_val} lpm)")
                # Consultamos a Neo4j usando la condición 'Falla_Renal'
                recoms_card = obtener_recomendacion_neo4j("Taquicardia", "Falla_Renal")
                c1, c2 = st.columns(2)
                c1.warning("⚠️ Acción Bloqueada: Fármacos de excreción renal rápida")
                c2.success("✅ Sugerencias Seguras:\n" + ("\n".join([f"- {r}" for r in recoms_card]) if recoms_card else "Consultar protocolo"))
                st.markdown("---")

            # --- ESTADO ESTABLE ---
            if not visible:
                st.success("✅ PACIENTE ESTABLE: Parámetros dentro del rango de normalidad.")

        time.sleep(0.5)

else:
    # --- MODO REPORTE FINAL (Lo que sale al pulsar el botón) ---
    st.balloons()
    st.title("📋 Reporte Post-Operatorio Final")
    st.markdown("---")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Resumen de Seguridad")
        if st.session_state.log_final:
            st.warning("Se detectaron y mitigaron los siguientes eventos:")
            for e in st.session_state.log_final:
                st.write(f"❌ {e}")
        else:
            st.success("Procedimiento finalizado sin incidencias críticas.")
    
    with col_b:
        st.subheader("💡 Recomendaciones de Egreso")
        st.info("""
        - Continuar monitoreo de función renal por 24h.
        - Mantener normotermia y posición neutra.
        - Control de electrolitos en sangre.
        """)
    
    st.markdown("---")
    st.write("Sistema NeuroSafe v1.0 - Reporte generado automáticamente vía Neo4j.")