from login_screen import login_screen
from slot_screen import show_slot_screen
from select_screen import run_select_screen
from level_manager import run_level
from save_manager import save_game, load_game
from blockchain import Blockchain
from datetime import datetime
import uuid

def main():
    while True:
        user_info = login_screen()
        if not user_info:
            print("❌ No se inició sesión.")
            return

        print(f"📧 Sesión iniciada como: {user_info['email']}")

        while True:
            character = None
            save_data = {}
            blockchain = Blockchain()

            choice, slot_index = show_slot_screen(user_info)
            if not choice or not slot_index:
                print("🚫 No se seleccionó ninguna opción.")
                break

            if choice == "new":
                character = run_select_screen(user_info)
                if not character:
                    print("🚫 Selección cancelada.")
                    continue

                save_data = {
                    "email": user_info["email"],
                    "character": character,
                    "level": 1,
                    "health": 100,
                    "energy": 50,
                    "timestamp": datetime.now().isoformat(),
                    "session_id": str(uuid.uuid4())
                }
                save_game(save_data, slot_index)
                blockchain.save_chain(slot_index, user_info["email"])
                print(f"✅ Progreso guardado en slot {slot_index} para {character}")

            elif choice == "continue":
                save_data = load_game(slot_index, user_info["email"])
                if not save_data:
                    print(f"⚠️ No hay partida guardada en slot {slot_index} para este usuario.")
                    continue

                character = save_data.get("character")
                if not character:
                    print("⚠️ No se encontró personaje en la partida guardada.")
                    continue

                blockchain.load_chain(slot_index, user_info["email"])
                blockchain.estado_actual = save_data
                blockchain.verify_integrity()
                print(f"🔁 Cargando personaje guardado en slot {slot_index}: {character}")

            if character:
                while True:
                    nivel_actual = save_data.get("level", 1)
                    if nivel_actual > 3:
                        print("🎉 Todos los niveles completados.")
                        break

                    print(f"🎮 Iniciando nivel {nivel_actual} con {character}")
                    resultado = run_level(nivel_actual, slot_index, user_info["email"])  # ✅ corregido aquí

                    if resultado == "win":
                        save_data["level"] = nivel_actual + 1
                        save_data["health"] = max(save_data["health"] - 20, 0)
                        save_data["energy"] = min(save_data["energy"] + 30, 200)
                        blockchain.load_chain(slot_index, user_info["email"])
                        blockchain.add_block(nivel_actual)
                        blockchain.save_chain(slot_index, user_info["email"])
                        print(f"🏆 Nivel {nivel_actual} superado.")

                    elif resultado == "lose":
                        save_data["health"] = max(save_data["health"] - 40, 0)
                        save_data["energy"] = max(save_data["energy"] - 20, 0)
                        print(f"💀 Nivel {nivel_actual} fallido.")

                    elif resultado == "cerrado_guardado":
                        save_data = load_game(slot_index, user_info["email"])
                        blockchain.load_chain(slot_index, user_info["email"])
                        blockchain.add_block(nivel_actual)
                        blockchain.save_chain(slot_index, user_info["email"])
                        print(f"📥 Nivel cerrado con guardado.")

                    elif resultado == "cerrado_sin_guardar":
                        print("📥 Nivel cerrado sin guardar.")

                    else:
                        print(f"⚠️ Resultado inesperado: {resultado}")
                        break

                    save_data["timestamp"] = datetime.now().isoformat()
                    save_data["session_id"] = str(uuid.uuid4())
                    save_game(save_data, slot_index)
                    print(f"💾 Progreso actualizado en slot {slot_index}.")

                    if resultado != "win":
                        break
            else:
                print("❌ No se seleccionó ningún personaje.")

if __name__ == "__main__":
    main()
