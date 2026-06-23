import redis
import time
import random
import math
import os
from dotenv import load_dotenv

load_dotenv()
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', '6379'))

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)

print("🧹 Preparando Quirófano...")
r.flushall()

# Ficha Técnica de la Paciente
r.hset('paciente:ammy:info', mapping={
    "nombre": "Ammy Kim",
    "edad": 23,
    "sangre": "O+",
    "historial": "Falla Renal, Alergia a Contrastes"
})

def cirugia_en_vivo():
    print("⚡ Iniciando transmisión multisensores con MÚLTIPLES CRISIS...")
    t = 0
    while True:
        t += 1
        
        # EL MOTOR DE LAS 3 CRISIS (Un ciclo de 400 "ticks")
        ciclo = t % 400
        tipo_crisis = 0 # 0 = Normal
        
        if 100 < ciclo <= 150:
            tipo_crisis = 1 # Crisis 1: Neurológica (Baja PPC)
        elif 200 < ciclo <= 250:
            tipo_crisis = 2 # Crisis 2: Respiratoria (Baja SpO2)
        elif 300 < ciclo <= 350:
            tipo_crisis = 3 # Crisis 3: Cardíaca (Taquicardia)

        # Valores base normales
        ecg = random.uniform(70, 85)
        eeg = 15 + math.sin(t) * 5 + random.uniform(-2, 2)
        pic = 14 + math.sin(t*0.1) + random.uniform(-1,1)
        pam = random.uniform(85, 100)
        spo2 = random.uniform(97, 100)

        # Aplicar los síntomas dependiendo de la crisis
        if tipo_crisis == 1:
            pic += random.uniform(12, 18) # Sube la presión cerebral
            pam -= random.uniform(20, 25) # Cae la presión arterial
        elif tipo_crisis == 2:
            spo2 -= random.uniform(10, 15) # Cae el oxígeno
            ecg += random.uniform(10, 20)  # El corazón se acelera un poco
        elif tipo_crisis == 3:
            ecg += random.uniform(50, 70)  # Taquicardia severa
            pam -= random.uniform(10, 20)  # Baja presión

        pipe = r.pipeline()
        # Guardar valores actuales
        pipe.hset('paciente:ammy:sensores', mapping={
            'ECG': round(ecg, 1), 'EEG': round(eeg, 1),
            'PIC': round(pic, 1), 'PAM': round(pam, 1),
            'SpO2': round(spo2, 1)
        })
        
        # Historiales
        for k, v in zip(['ecg', 'eeg', 'pic', 'pam', 'spo2'], [ecg, eeg, pic, pam, spo2]):
            pipe.lpush(f'paciente:ammy:hist_{k}', round(v, 2))
            pipe.ltrim(f'paciente:ammy:hist_{k}', 0, 99) 
            
        pipe.execute()
        time.sleep(0.1)

if __name__ == "__main__":
    cirugia_en_vivo()