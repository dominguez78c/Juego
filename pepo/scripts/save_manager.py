import os
import json

def save_game(data, slot_index):
    email = data.get("email", "anonimo").replace("@", "_at_").replace(".", "_")
    filename = f"{email}_slot_{slot_index}.json"
    save_path = os.path.join("save_data", filename)

    try:
        with open(save_path, "w") as f:
            json.dump(data, f, indent=2)
        print(f"💾 Guardado en {filename}")
    except Exception as e:
        print(f"⚠️ Error al guardar: {e}")

def load_game(slot_index, user_email):
    email = user_email.replace("@", "_at_").replace(".", "_")
    filename = f"{email}_slot_{slot_index}.json"
    save_path = os.path.join("save_data", filename)

    if os.path.exists(save_path):
        try:
            with open(save_path, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ Error al cargar: {e}")
    return None
