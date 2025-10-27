from firebase_config import db

def save_session(user_email, character, level, health, energy):
    """
    Guarda una sesión de juego para un personaje específico del usuario.
    """
    doc_ref = db.collection("users").document(user_email).collection("sessions").document(character)
    doc_ref.set({
        "character": character,
        "level": level,
        "health": health,
        "energy": energy
    })
    print(f"✅ Sesión guardada para {character} en nivel {level}")

def load_sessions(user_email):
    """
    Carga todas las sesiones guardadas del usuario.
    """
    sessions_ref = db.collection("users").document(user_email).collection("sessions")
    sessions = [doc.to_dict() for doc in sessions_ref.stream()]
    print(f"📦 Se encontraron {len(sessions)} sesiones para {user_email}")
    return sessions
