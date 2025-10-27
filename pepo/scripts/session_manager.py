import uuid
from datetime import datetime
from firebase_config import db

def create_session(user_info, device="PC"):
    session_id = str(uuid.uuid4())
    session_data = {
        "session_id": session_id,
        "user": user_info["name"],
        "email": user_info["email"],
        "device": device,
        "timestamp": datetime.now().isoformat()
    }
    db.collection("sessions").add(session_data)
    return session_data


def get_sessions_for_user(user_email):
    sessions = db.collection("sessions").where("email", "==", user_email).stream()
    return [s.to_dict() for s in sessions]

def close_session(session_id):
    docs = db.collection("sessions").where("session_id", "==", session_id).stream()
    for doc in docs:
        db.collection("sessions").document(doc.id).delete()
