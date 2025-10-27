import pygame
import os
from datetime import datetime
import uuid
from player import Player
from enemy import Enemy
from save_manager import load_game, save_game
from select_screen import run_select_screen
from firebase_config import db

def draw_health_bar(surface, x, y, current, max_health, color):
    width = 200
    height = 20
    fill = max(0, int((current / max_health) * width))
    border_rect = pygame.Rect(x, y, width, height)
    fill_rect = pygame.Rect(x, y, fill, height)
    pygame.draw.rect(surface, color, fill_rect)
    pygame.draw.rect(surface, (255, 255, 255), border_rect, 2)

def run_level(nivel_actual, slot_index, user_email):
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 72)

    levels = [
        {"background": "bodega aurrera.jpg", "enemy": "enemy"},
        {"background": "farmacias similares.jpg", "enemy": "mama_lucha"},
        {"background": "oxxo.png", "enemy": "simi"}
    ]

    data = load_game(slot_index, user_email)
    character = data["character"] if data else "simi"
    nivel_actual = data["level"] if data else 1

    # 🔧 Variables para entorno dinámico
    background = None
    enemy = None
    level_data = None
    enemy_name = None

    characters_path = os.path.join("assets", "characters")
    available_characters = [
        name for name in os.listdir(characters_path)
        if os.path.isdir(os.path.join(characters_path, name))
        and all(os.path.exists(os.path.join(characters_path, name, f"{action}.png")) for action in ["idle", "punch", "kick"])
    ]

    def actualizar_entorno():
        nonlocal background, enemy, level_data, enemy_name
        if nivel_actual > len(levels):
            return
        level_data = levels[nivel_actual - 1]
        background_path = os.path.join("assets", "characters", "backgrounds", level_data["background"])
        if os.path.exists(background_path):
            background = pygame.image.load(background_path)
            background = pygame.transform.scale(background, (800, 600))
            print(f"✅ Fondo cargado: {background_path}")
        else:
            background = pygame.Surface((800, 600))
            background.fill((50, 50, 50))
            print(f"⚠️ Fondo no encontrado: {background_path}")
        enemy_name = level_data["enemy"]
        if enemy_name == character:
            enemy_candidates = [name for name in available_characters if name != character]
            enemy_name = enemy_candidates[0] if enemy_candidates else "enemy"
        print(f"😈 Enemigo actualizado: {enemy_name}")
        enemy = Enemy(600, 400, enemy_name)

    def actualizar_nivel(doc_snapshot, changes, read_time):
        nonlocal nivel_actual
        for doc in doc_snapshot:
            new_data = doc.to_dict()
            nuevo_nivel = new_data.get("level", nivel_actual)
            if nuevo_nivel != nivel_actual:
                print(f"🔄 Nivel cambiado desde Firestore: {nuevo_nivel}")
                nivel_actual = nuevo_nivel
                pygame.display.set_caption(f"Nivel {nivel_actual}")
                actualizar_entorno()

    slot_doc_ref = db.collection(f"{user_email}_slot_{slot_index}").document("chain").collection("chain").document(str(slot_index))
    slot_doc_ref.on_snapshot(actualizar_nivel)

    actualizar_entorno()
    player = Player(100, 400, character)
    player.is_jumping = False
    player.jump_velocity = 0
    player.ground_y = player.rect.y

    running = True
    result_text = None
    result_timer = 0

    while running:
        screen.blit(background, (0, 0))
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.rect.x -= 5
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.rect.x += 5

        if keys[pygame.K_SPACE] and not player.is_jumping:
            player.is_jumping = True
            player.jump_velocity = -25
            player.ground_y = player.rect.y

        if player.is_jumping:
            player.rect.y += player.jump_velocity
            player.jump_velocity += 1
            if player.rect.y >= player.ground_y:
                player.rect.y = player.ground_y
                player.is_jumping = False

        player.rect.x = max(0, min(player.rect.x, 800 - player.rect.width))
        player.rect.y = max(0, min(player.rect.y, 600 - player.rect.height))

        if player.rect.colliderect(enemy.rect):
            overlap_x = player.rect.centerx - enemy.rect.centerx
            if overlap_x < 0:
                player.rect.x -= 0
                enemy.rect.x += 0
            else:
                player.rect.x += 0
                enemy.rect.x -= 0

        enemy.rect.x = max(0, min(enemy.rect.x, 800 - enemy.rect.width))
        enemy.rect.y = max(0, min(enemy.rect.y, 600 - enemy.rect.height))

        current_time = pygame.time.get_ticks()
        if keys[pygame.K_z]:
            if current_time - player.last_attack_time > 1000:
                player.punch()
                if player.rect.colliderect(enemy.rect):
                    enemy.health -= 13
                    print(f"👊 Golpeaste al enemigo. Vida restante: {enemy.health}")
                player.last_attack_time = current_time
        elif keys[pygame.K_x]:
            if current_time - player.last_attack_time > 1000:
                player.kick()
                if player.rect.colliderect(enemy.rect):
                    enemy.health -= 10
                    print(f"🦵 Patada al enemigo. Vida restante: {enemy.health}")
                player.last_attack_time = current_time
        else:
            player.idle()

        enemy.update(player)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                confirm = mostrar_confirmacion_guardado(screen, character, nivel_actual)
                if confirm == "guardar":
                    next_level = nivel_actual
                    if enemy.health <= 0:
                        next_level += 1
                    save_game({
                        "email": data.get("email", ""),
                        "character": character,
                        "level": next_level,
                        "health": player.health,
                        "energy": player.energy,
                        "timestamp": datetime.now().isoformat(),
                        "session_id": str(uuid.uuid4())
                    }, slot_index)
                    print(f"💾 Partida guardada al cerrar. Nivel registrado: {next_level}")
                    pygame.quit()
                    return "cerrado_guardado"
                elif confirm == "no_guardar":
                    print("🚪 Saliste sin guardar.")
                    pygame.quit()
                    return "cerrado_sin_guardar"
                elif confirm == "cancelar":
                    print("↩️ Cancelaste el cierre. Regresando al juego.")
                    continue

        screen.blit(enemy.image, enemy.rect)
        screen.blit(player.image, player.rect)

        draw_health_bar(screen, 50, 50, player.health, 100, (0, 255, 0))
        draw_health_bar(screen, 550, 50, enemy.health, 100, (255, 0, 0))

        if player.health <= 0 and not result_text:
            result_text = font.render("PERDISTE", True, (255, 0, 0))
            result_timer = pygame.time.get_ticks()
            print("🟥 El jugador ha perdido")
        elif enemy.health <= 0 and not result_text:
            result_text = font.render("GANASTE", True, (0, 255, 0))
            result_timer = pygame.time.get_ticks()
            print("🟩 El jugador ha ganado")

        if result_text:
            screen.blit(result_text, (250, 250))
            if pygame.time.get_ticks() - result_timer > 3000:
                if enemy.health <= 0:
                    next_level = nivel_actual + 1
                    save_game({
                        "email": data.get("email", ""),
                        "character": character,
                        "level": next_level,
                        "health": player.health,
                        "energy": player.energy,
                        "timestamp": datetime.now().isoformat(),
                        "session_id": str(uuid.uuid4())
                    }, slot_index)
                    print(f"✅ Nivel {nivel_actual} superado. Guardado nivel {next_level}")
                    pygame.quit()
                    return "win"
                else:
                    print(f"💀 Nivel {nivel_actual} fallido. No se avanza.")
                    pygame.quit()
                    return "lose"

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    return "lose"


def mostrar_confirmacion_guardado(surface, character, level_number):
    font = pygame.font.SysFont(None, 32)
    clock = pygame.time.Clock()

    confirm_rect = pygame.Rect(200, 200, 400, 200)
    yes_button = pygame.Rect(220, 300, 100, 40)
    no_button = pygame.Rect(340, 300, 100, 40)
    cancel_button = pygame.Rect(460, 300, 100, 40)

    while True:
        surface.fill((30, 30, 30))
        pygame.draw.rect(surface, (60, 60, 60), confirm_rect)
        pygame.draw.rect(surface, (0, 200, 0), yes_button)
        pygame.draw.rect(surface, (200, 0, 0), no_button)
        pygame.draw.rect(surface, (100, 100, 100), cancel_button)

        mensaje = f"¿Guardar partida de {character} en nivel {level_number}?"
        texto = font.render(mensaje, True, (255, 255, 255))
        texto_rect = texto.get_rect(center=(confirm_rect.centerx, confirm_rect.y + 50))
        surface.blit(texto, texto_rect)

        surface.blit(font.render("Sí", True, (255, 255, 255)), (yes_button.x + 30, yes_button.y + 8))
        surface.blit(font.render("No", True, (255, 255, 255)), (no_button.x + 30, no_button.y + 8))
        surface.blit(font.render("Cancelar", True, (255, 255, 255)), (cancel_button.x + 10, cancel_button.y + 8))

        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                if yes_button.collidepoint(event.pos):
                    return "guardar"
                elif no_button.collidepoint(event.pos):
                    return "no_guardar"
                elif cancel_button.collidepoint(event.pos):
                    return "cancelar"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "cancelar"

        pygame.display.flip()
        clock.tick(30)

