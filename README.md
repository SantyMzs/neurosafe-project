# NeuroSafe Project

Sistema académico de monitoreo quirúrgico inteligente desarrollado con **Python, Streamlit, Redis y Neo4j**. El proyecto simula signos vitales de un paciente, almacena telemetría en Redis y consulta un grafo de conocimiento en Neo4j para mostrar recomendaciones seguras ante eventos críticos.

> Proyecto de simulación educativa. No está diseñado para uso médico real.

## Tecnologías utilizadas

- Python
- Streamlit
- Redis
- Neo4j
- Pandas
- Simulación de sensores
- Bases de datos NoSQL
- Dashboard interactivo

## Funcionalidades principales

- Dashboard web de monitoreo quirúrgico con Streamlit.
- Simulación de señales fisiológicas: ECG, EEG, PIC, PAM y SpO2.
- Cálculo de PPC mediante valores de PAM y PIC.
- Generación de alertas ante crisis neurológicas, respiratorias y cardíacas.
- Almacenamiento de telemetría en Redis.
- Consulta de recomendaciones clínicas simuladas en Neo4j.
- Bloqueo de acciones contraindicadas según condición del paciente.
- Reporte final posterior al monitoreo.

## Estructura del proyecto

```text
neurosafe-project/
├── app.py
├── simulador_sensores.py
├── orquestador.py
├── limpiar_redis.py
├── neo4j_setup.cypher
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Instalación

1. Clonar el repositorio:

```bash
git clone https://github.com/SantyMzs/neurosafe-project.git
cd neurosafe-project
```

2. Crear un entorno virtual:

```bash
python -m venv .venv
```

3. Activar el entorno virtual en Windows:

```bash
.venv\Scripts\activate
```

4. Instalar dependencias:

```bash
pip install -r requirements.txt
```

5. Crear un archivo `.env` tomando como base `.env.example`:

```text
REDIS_HOST=localhost
REDIS_PORT=6379
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=tu_password
NEO4J_DATABASE=neurosafe
```

## Configuración de Neo4j

1. Crear una base de datos llamada `neurosafe`.
2. Abrir Neo4j Browser.
3. Copiar y ejecutar el contenido del archivo:

```text
neo4j_setup.cypher
```

Este archivo crea datos de ejemplo para eventos, acciones recomendadas y contraindicaciones.

## Ejecución

Abrir una terminal y ejecutar el simulador de sensores:

```bash
python simulador_sensores.py
```

En otra terminal, ejecutar el dashboard:

```bash
streamlit run app.py
```

Opcionalmente, para limpiar Redis:

```bash
python limpiar_redis.py
```

## Objetivo académico

El objetivo del proyecto es demostrar la integración de un sistema de monitoreo en tiempo real usando bases de datos NoSQL. Redis se utiliza para manejar datos temporales de sensores y Neo4j para representar relaciones entre eventos, recomendaciones y contraindicaciones.

## Autor

Santiago Mejía  
GitHub: [SantyMzs](https://github.com/SantyMzs)
