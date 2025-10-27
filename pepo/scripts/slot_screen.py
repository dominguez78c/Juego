import pygame
import sys
from datetime import datetime
from save_manager import load_game
from blockchain import Blockchain
from level_manager import run_level
from select_screen import seleccionar_personaje

pygame.init()
pygame.font.init()

def show_slot_screen(user_info):
    screen = pygame.display.set_mode((1000, 600))
    pygame.display.set_caption("Selecciona tu partida")

    BG_COLOR = (20, 20, 35)
    TEXT_COLOR = (230, 230, 230)
    TITLE_COLOR = (255, 215, 0)
    BUTTON_GREEN = (0, 180, 0)
    BUTTON_RED = (180, 0, 0)
    BUTTON_GRAY = (100, 100, 100)
    SLOT_COLOR = (80, 80, 90)
    PROGRESS_COLOR = (0, 180, 0)
    BUTTON_BLUE = (0, 90, 200)  # ✅ Color azul para botón "Nuevo juego"

    pygame.font.init()
    font_title = pygame.font.SysFont("arial", 40, True)
    font_sub = pygame.font.SysFont("arial", 16)
    font_button = pygame.font.SysFont("arial", 18, True)

    slots = []
    integridad_slots = []

    for i in range(1, 4):
        partida = load_game(i, user_info["email"])

        blockchain = Blockchain()
        estado = "no encontrada"

        if blockchain.load_chain(i, user_info["email"]):
            estado = "válida" if blockchain.verify_integrity() else "comprometida"

        integridad_slots.append(estado)

        if partida:
            progress = min(partida.get("level", 1) * 33, 100)
            slots.append({
                "index": i,
                "name": partida.get("character", f"Slot {i}"),
                "level": partida.get("level"),
                "health": partida.get("health"),
                "energy": partida.get("energy"),
                "date": partida.get("timestamp", ""),
                "progress": progress
            })
        else:
            slots.append({
                "index": i,
                "name": "Slot vacío",
                "level": None,
                "health": None,
                "energy": None,
                "date": None,
                "progress": 0
            })

    slot_rects = []
    button_rects = []
    slot_width = 280
    slot_height = 280
    spacing = 60
    total_width = 3 * slot_width + 2 * spacing
    start_x = (1000 - total_width) // 2
    y_top = 160

    for i in range(3):
        x = start_x + (slot_width + spacing) * i
        slot_rects.append(pygame.Rect(x, y_top, slot_width, slot_height))

    table_buttons = [
        {"rect": pygame.Rect(220, 540, 200, 40), "label": "Tabla de bloques", "action": lambda: mostrar_tabla_hash_en_ventana(screen, user_info["email"])},
        {"rect": pygame.Rect(580, 540, 200, 40), "label": "Verificar integridad", "action": lambda: ver_integridad(user_info["email"])}
    ]

    clock = pygame.time.Clock()

    while True:
        screen.fill(BG_COLOR)
        draw_text(screen, f"Bienvenido, {user_info['name']}", font_title, TITLE_COLOR, (50, 50))
        draw_text(screen, "Selecciona un slot para continuar o iniciar un nuevo juego", font_sub, TEXT_COLOR, (50, 120))

        button_rects.clear()

        for i, slot in enumerate(slots):
            pygame.draw.rect(screen, SLOT_COLOR, slot_rects[i], border_radius=6)
            pygame.draw.rect(screen, (180, 180, 180), slot_rects[i], 2, border_radius=6)
            x, y, w, h = slot_rects[i]
            padding = 15

            estado = integridad_slots[i]
            if estado == "válida":
                color_estado = (0, 200, 0)
                texto_estado = "✅ Cadena válida"
            elif estado == "comprometida":
                color_estado = (255, 165, 0)
                texto_estado = "⚠️ Cadena comprometida"
            else:
                color_estado = (200, 0, 0)
                texto_estado = "❌ Cadena no encontrada"
            draw_text(screen, texto_estado, font_sub, color_estado, (x + padding, y + h - 140))
            draw_text(screen, f"{slot['progress']}%", font_sub, TEXT_COLOR, (x + w//2 - 20, y + h - 115))

            progress_width = int((w - 2*padding) * slot['progress'] / 100)
            pygame.draw.rect(screen, (50, 50, 70), (x + padding, y + h - 95, w - 2*padding, 20), border_radius=5)
            pygame.draw.rect(screen, PROGRESS_COLOR, (x + padding, y + h - 95, progress_width, 20), border_radius=5)

            if slot["level"]:
                draw_text(screen, slot["name"], font_sub, (255, 255, 255), (x + padding, y + 30))
                draw_text(screen, f"Nivel: {slot['level']}  Salud: {slot['health']}  Energía: {slot['energy']}", font_sub, TEXT_COLOR, (x + padding, y + 70))
                draw_text(screen, f"Guardado: {slot['date']}", font_sub, TEXT_COLOR, (x + padding, y + 100))
                btn = pygame.Rect(x + (w - 120)//2, y + h - 50, 120, 40)
                pygame.draw.rect(screen, BUTTON_GREEN, btn, border_radius=5)
                draw_text(screen, "Continuar", font_button, (255, 255, 255), (btn.x + 20, btn.y + 10))
                button_rects.append((btn, "continue", slot))
            else:
                draw_text(screen, "Slot vacío", font_sub, (200, 200, 200), (x + padding, y + 60))
                draw_text(screen, "Sin partida guardada", font_sub, (200, 200, 200), (x + padding, y + 90))
                btn = pygame.Rect(x + (w - 140)//2, y + h - 50, 140, 40)
                pygame.draw.rect(screen, BUTTON_BLUE, btn, border_radius=5)
                draw_text(screen, "Nuevo juego", font_button, (255, 255, 255), (btn.x + 15, btn.y + 10))
                button_rects.append((btn, "new", slot))

        for btn in table_buttons:
            pygame.draw.rect(screen, BUTTON_GRAY, btn["rect"], border_radius=5)
            text_surface = font_button.render(btn["label"], True, (255, 255, 255))
            text_x = btn["rect"].x + (btn["rect"].width - text_surface.get_width()) // 2
            text_y = btn["rect"].y + (btn["rect"].height - text_surface.get_height()) // 2
            screen.blit(text_surface, (text_x, text_y))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if confirmar_salida(screen):
                    pygame.quit()
                    return None, None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos
                for rect, choice, slot in button_rects:
                    if rect.collidepoint(mouse_pos):
                        pygame.quit()
                        return choice, slot["index"]
                for btn in table_buttons:
                    if btn["rect"].collidepoint(mouse_pos):
                        btn["action"]()

        pygame.display.flip()
        clock.tick(30)

def draw_text(surface, text, font, color, pos):
    text_obj = font.render(text, True, color)
    surface.blit(text_obj, pos)

def ver_integridad(user_email):
    for i in range(1, 4):
        blockchain = Blockchain()
        if blockchain.load_chain(i, user_email):
            estado = "válida" if blockchain.verify_integrity() else "comprometida"
        else:
            estado = "no encontrada"
        print(f"🔍 Slot {i}: {estado}")

def confirmar_salida(screen):
    dialog_width, dialog_height = 400, 180
    dialog = pygame.Surface((dialog_width, dialog_height))
    dialog.fill((40, 40, 50))
    font = pygame.font.SysFont("arial", 20)
    font_button = pygame.font.SysFont("arial", 18, True)  # ✅ Definido aquí

    draw_text(dialog, "¿Deseas salir del juego?", font, (255, 255, 255), (80, 40))

    btn_si = pygame.Rect(60, 100, 100, 40)
    btn_no = pygame.Rect(240, 100, 100, 40)

    pygame.draw.rect(dialog, (0, 180, 0), btn_si, border_radius=5)
    pygame.draw.rect(dialog, (180, 0, 0), btn_no, border_radius=5)

    draw_text(dialog, "Sí", font_button, (255, 255, 255), (btn_si.x + 35, btn_si.y + 8))
    draw_text(dialog, "No", font_button, (255, 255, 255), (btn_no.x + 35, btn_no.y + 8))

    dialog_rect = dialog.get_rect(center=(500, 300))
    screen.blit(dialog, dialog_rect)
    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos
                if btn_si.move(dialog_rect.topleft).collidepoint(mouse_pos):
                    return True
                if btn_no.move(dialog_rect.topleft).collidepoint(mouse_pos):
                    return False
        pygame.time.wait(10)
def mostrar_tabla_hash_en_ventana(screen, user_email):
    from firebase_config import db
    WIDTH, HEIGHT = 800, 500
    overlay = pygame.Surface((WIDTH, HEIGHT))
    font = pygame.font.SysFont("arial", 16)

    lines = []
    for slot in range(1, 4):
        try:
            doc_id = f"{user_email}_slot_{slot}"
            doc = db.collection("blockchains").document(doc_id).get()
            if doc.exists:
                data = doc.to_dict()
                chain = data.get("chain", [])
                if chain:
                    lines.append((f"Slot {slot}", (255, 215, 0)))
                    for block in chain:
                        hash_val = block.get("hash", "-")
                        lines.append((f"  Hash: {hash_val}", (180, 255, 180)))
                else:
                    lines.append((f"Slot {slot}: ❌ Cadena vacía", (255, 100, 100)))
            else:
                lines.append((f"Slot {slot}: ❌ Cadena no encontrada", (255, 100, 100)))
        except Exception as e:
            lines.append((f"Slot {slot}: ❌ Error al leer", (255, 0, 0)))
        lines.append(("", (0, 0, 0)))

    scroll = 0
    line_h = 22
    view_height = 400
    content_height = len(lines) * line_h
    max_scroll = max(0, content_height - view_height)

    scroll_bar_width = 12
    scroll_bar_x = WIDTH - scroll_bar_width - 20
    scroll_bar_area = pygame.Rect(scroll_bar_x, 50, scroll_bar_width, view_height)
    dragging = False
    drag_offset_y = 0

    cerrar_btn = pygame.Rect(WIDTH - 150, HEIGHT - 50, 120, 35)

    while True:
        overlay.fill((30, 30, 40))
        y = 50
        start_line = int(scroll / line_h)
        end_line = start_line + int(view_height / line_h)
        visible_lines = lines[start_line:end_line]

        for text, color in visible_lines:
            draw_text(overlay, text, font, color, (40, y))
            y += line_h

        # Dibujar barra de scroll
        if content_height > view_height:
            scroll_ratio = scroll / max_scroll if max_scroll > 0 else 0
            bar_height = max(40, int(view_height * view_height / content_height))
            bar_y = 50 + int((view_height - bar_height) * scroll_ratio)
            scroll_bar_rect = pygame.Rect(scroll_bar_x, bar_y, scroll_bar_width, bar_height)
            pygame.draw.rect(overlay, (100, 100, 100), scroll_bar_area)
            pygame.draw.rect(overlay, (180, 180, 180), scroll_bar_rect)

        pygame.draw.rect(overlay, (180, 0, 0), cerrar_btn, border_radius=5)
        draw_text(overlay, "Cerrar", font, (255, 255, 255), (cerrar_btn.x + 30, cerrar_btn.y + 8))

        screen.blit(overlay, (100, 50))
        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return
            elif e.type == pygame.MOUSEBUTTONDOWN:
                if cerrar_btn.move(100, 50).collidepoint(e.pos):
                    return
                if content_height > view_height and scroll_bar_rect.move(100, 50).collidepoint(e.pos):
                    dragging = True
                    drag_offset_y = e.pos[1] - scroll_bar_rect.y - 50
            elif e.type == pygame.MOUSEBUTTONUP:
                dragging = False
            elif e.type == pygame.MOUSEMOTION and dragging:
                mouse_y = e.pos[1] - 50
                new_y = max(50, min(mouse_y - drag_offset_y, 50 + view_height - bar_height))
                scroll_ratio = (new_y - 50) / (view_height - bar_height)
                scroll = int(scroll_ratio * max_scroll)
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_DOWN:
                    scroll = min(scroll + 30, max_scroll)
                elif e.key == pygame.K_UP:
                    scroll = max(scroll - 30, 0)
