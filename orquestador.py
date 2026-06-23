import redis
from neo4j import GraphDatabase
import time
import os
from dotenv import load_dotenv

load_dotenv()

# --- CONFIGURACIÓN DE CONEXIONES ---
NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', 'tu_password')
NEO4J_DATABASE = os.getenv('NEO4J_DATABASE', 'neurosafe')
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', '6379'))

class MotorInferencia:
    def __init__(self):
        # Conexión a Redis
        self.r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)
        # Conexión a Neo4j
        self.driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    def consultar_protocolo(self, alerta):
        """Consulta el grafo en Neo4j para buscar la recomendación médica"""
        
        # Esta consulta busca el evento que dispara una acción en tu grafo
        query = """
        MATCH (e:Evento {nombre: $alerta})-[:DISPARA]->(a:Accion)
        RETURN a
        LIMIT 1
        """
        
        # Ojo: Asegúrate de que el nombre de la BD sea el correcto (suele ser 'neo4j' o el que creaste 'neurosafe')
        with self.driver.session(database=NEO4J_DATABASE) as session: 
            result = session.run(query, alerta=alerta)
            encontro_resultado = False
            
            for record in result:
                encontro_resultado = True
                nodo_accion = record['a']
                print("\n" + "="*50)
                print(f"⚕️ RECOMENDACIÓN MÉDICA DE NEO4J:")
                print(f"👉 {nodo_accion['nombre']} ({nodo_accion['tipo']})")
                print("="*50 + "\n")
                
            if not encontro_resultado:
                 print("\n⚠️ Alerta registrada, pero no se encontró un protocolo en el grafo.\n")

    def monitorear(self):
        print("Iniciando Motor de Inferencia (Orquestador)... Esperando telemetría.")
        try:
            while True:
                # 1. Leer los datos EN VIVO desde Redis
                datos = self.r.hgetall('paciente:101:telemetria_actual')
                
                if datos and 'PIC' in datos:
                    pic_actual = float(datos['PIC'])
                    print(f"Monitoreando -> PIC actual: {pic_actual} mmHg")
                    
                    # 2. Regla de negocio: Umbral crítico de isquemia
                    if pic_actual > 22.0:
                        print("\n🚨 ¡ALERTA CRÍTICA! PIC > 22 mmHg DETECTADA 🚨")
                        print("Consultando a Neo4j el protocolo a seguir...")
                        
                        # 3. Disparar consulta hacia Neo4j
                        self.consultar_protocolo("PIC_ALTA") 
                        
                        # Pausa de 10 segundos para no saturar la pantalla con la misma alerta
                        time.sleep(10) 
                        
                time.sleep(1) # Intervalo de lectura
                
        except KeyboardInterrupt:
            print("\nMotor de inferencia detenido.")
        finally:
            self.driver.close()

if __name__ == "__main__":
    motor = MotorInferencia()
    motor.monitorear()