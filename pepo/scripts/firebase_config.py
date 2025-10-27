
import sys
print("🧠 Usando Python desde:", sys.executable)

import firebase_admin
from firebase_admin import credentials, firestore

# ✅ Ruta segura al archivo de credenciales
# Usa doble backslash o cadena raw para evitar errores con "\"
cred_path = r"C:\Users\andre\OneDrive\Desktop\pepo\scripts\video-juego-6748b-firebase-adminsdk-fbsvc-29473e0a13.json"

try:
    # 🔐 Inicializar Firebase con credenciales
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)

    # 🔗 Conectar con Firestore
    db = firestore.client()

    print("✅ Firebase inicializado correctamente")

except Exception as e:
    print(f"❌ Error al inicializar Firebase: {e}")
