import pygame
import json
import os
from session_manager import get_sessions_for_user

def run_select_screen(user_info):
    os.makedirs("save_data", exist_ok=True)
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Selecciona tu personaje")

    # 🖼️ Cargar fondo con validación
    bg_path = "assets/characters/backgrounds/bodega aurrera.jpg"
    if os.path.exists(bg_path):
        bg = pygame.image.load(bg_path)
        bg = pygame.transform.scale(bg, (800, 600))
    else:
        print(f"⚠️ Fondo no encontrado: {bg_path}")
        bg = pygame.Surface((800, 600))
        bg.fill((30, 30, 30))  # Fondo gris

    # 🧍‍♂️ Cargar sprites de personajes válidos
    characters = {
        "simi": "assets/characters/simi/esco.png",
        "mama_lucha": "assets/characters/mama_lucha/esco.png",
        "enemy": "assets/characters/enemy/esco.png"
    }

    sprites = {}
    rects = {}
    target_size = (100, 150)
    spacing = 200
    start_x = 100
    y_pos = 300

    for i, (name, path) in enumerate(characters.items()):
        if os.path.exists(path):
            sprite = pygame.image.load(path)
            sprite = pygame.transform.scale(sprite, target_size)
            print(f"✅ Sprite cargado: {path}")
        else:
            sprite = pygame.Surface(target_size)
            sprite.fill((255, 0, 0))
            print(f"🟥 Sprite faltante: {path}")
        sprites[name] = sprite
        x = start_x + i * spacing
        rects[name] = sprite.get_rect(topleft=(x, y_pos))

    selected_character = None
    running = True
    font = pygame.font.SysFont(None, 24)

    while running:
        screen.blit(bg, (0, 0))

        # Mostrar sesiones activas arriba
        sessions = get_sessions_for_user(user_info["email"])
        y_session = 20
        for s in sessions:
            text = f"Sesión: {s['timestamp']} en {s['device']}"
            screen.blit(font.render(text, True, (255, 255, 255)), (20, y_session))
            y_session += 25
        # Texto grande estilo gaming en azul fuerte
        titulo_font = pygame.font.SysFont("Impact", 64)  # O usa Font("ruta.ttf", 64) si tienes fuente personalizada
        titulo = titulo_font.render("Selecciona tu personaje", True, (25, 25, 112))  # Azul fuerte
        titulo_rect = titulo.get_rect(center=(400, 200))
        screen.blit(titulo, titulo_rect)


        # Mostrar sprites
        for name in characters:
            screen.blit(sprites[name], rects[name])
            label = font.render(name, True, (255, 255, 255))
            label_rect = label.get_rect(center=(rects[name].centerx, rects[name].bottom + 20))
            screen.blit(label, label_rect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for name in rects:
                    if rects[name].collidepoint(event.pos):
                        selected_character = name

        if selected_character:
            save_path = os.path.join("save_data", "save_game.json")
            try:
                json.dump({
                    "email": user_info["email"],
                    "character": selected_character,
                    "level": 1,
                    "health": 100,
                    "energy": 50
                }, open(save_path, "w"), indent=2)
                print(f"✅ Personaje guardado: {selected_character} para {user_info['email']}")
            except Exception as e:
                print(f"⚠️ Error al guardar el personaje: {e}")
            running = False

        pygame.display.flip()
        pygame.time.Clock().tick(30)

    pygame.quit()
    return selected_character

# ✅ Alias para importación desde slot_screen.py
seleccionar_personaje = run_select_screen
