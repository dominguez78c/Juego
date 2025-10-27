from firebase_config import db

def user_exists(username):
    """
    Verifica si el nombre de usuario ya está registrado.
    """
    query = db.collection("users").where("name", "==", username).get()
    return len(query) > 0

def register_user(email, name, birthdate, password):
    """
    Registra un nuevo usuario en Firestore si no existe.
    """
    user_ref = db.collection("users").document(email)
    if not user_ref.get().exists and not user_exists(name):
        user_ref.set({
            "email": email,
            "name": name,
            "birthdate": birthdate,  # formato dd/mm/yyyy
            "password": password     # ⚠️ En producción, usar hash
        })
        print(f"✅ Usuario registrado: {name} ({email})")
        return True
    else:
        print(f"🔁 Usuario ya existe: {name} o correo duplicado")
        return False

def get_user_info(email):
    """
    Obtiene todos los datos del usuario por correo.
    """
    user_ref = db.collection("users").document(email)
    doc = user_ref.get()
    if doc.exists:
        return doc.to_dict()
    else:
        print(f"❌ Usuario no encontrado: {email}")
        return None

def validate_login(identifier, password):
    """
    Permite iniciar sesión con correo o nombre de usuario.
    """
    if not identifier or not password:
        print("❌ Faltan datos para login.")
        return None

    if "@" in identifier:
        # Buscar por correo
        user_ref = db.collection("users").document(identifier)
        doc = user_ref.get()
        if not doc.exists:
            print(f"❌ Correo no registrado: {identifier}")
            return None
        user = doc.to_dict()
    else:
        # Buscar por nombre de usuario
        query = db.collection("users").where("name", "==", identifier).get()
        if not query:
            print(f"❌ Usuario no registrado: {identifier}")
            return None
        user = query[0].to_dict()

    if user["password"] != password:
        print(f"❌ Contraseña incorrecta para: {identifier}")
        return None

    print(f"✅ Login exitoso: {user['name']} ({user['email']})")
    return user

