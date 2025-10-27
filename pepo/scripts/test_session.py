from auth_manager import save_session, load_sessions

# Datos de prueba
user_email = "andrea@example.com"
character = "Ryu"
level = 3
health = 80
energy = 50

# Guardar sesión
save_session(user_email, character, level, health, energy)

# Cargar sesiones
sessions = load_sessions(user_email)
for s in sessions:
    print(f"{s['character']} - Nivel {s['level']} - HP {s['health']} - EN {s['energy']}")
