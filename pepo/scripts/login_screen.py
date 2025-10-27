import pygame
from datetime import datetime
from user_manager import register_user, get_user_info, user_exists, validate_login
from auth_manager import load_sessions
from session_manager import create_session  # ← nuevo import

def is_valid_email(email):
    return "@" in email and "." in email and len(email) >= 6

def is_valid_password(password):
    return len(password) >= 6

def is_adult(birthdate_str):
    try:
        birthdate = datetime.strptime(birthdate_str, "%d/%m/%Y")
        today = datetime.today()
        age = today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))
        return age >= 18
    except ValueError:
        return False

def login_screen():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Autenticación")

    font = pygame.font.SysFont(None, 32)
    mode = "login"
    active_field = "username"
    clock = pygame.time.Clock()

    input_username = ""
    input_email = ""
    input_password = ""
    input_birthdate = ""

    error_message = ""
    success_message = ""
    user_info = None

    base_y = 120
    spacing = 70

    fields = {
        "username": pygame.Rect(300, base_y + spacing * 0, 250, 40),
        "password": pygame.Rect(300, base_y + spacing * 1, 250, 40),
        "email": pygame.Rect(300, base_y + spacing * 2, 250, 40),
        "birthdate": pygame.Rect(300, base_y + spacing * 3, 250, 40)
    }

    button_rect = pygame.Rect(300, base_y + spacing * 5, 250, 40)
    link_rect = pygame.Rect(300, base_y + spacing * 6, 250, 30)

    while True:
        screen.fill((20, 20, 35))  # ✅ Azul oscuro como en la imagen


        title_font = pygame.font.SysFont(None, 56)  # Misma fuente, solo más grande
        title = "Iniciar sesión" if mode == "login" else "Crear una cuenta"
        title_surface = title_font.render(title, True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(400, 70))  # Centrado arriba
        screen.blit(title_surface, title_rect)



        # Etiquetas
        label = "Usuario o correo:" if mode == "login" else "Usuario:"
        screen.blit(font.render(label, True, (255, 255, 255)), (fields["username"].x - 200, fields["username"].y + 8))
        screen.blit(font.render("Contraseña:", True, (255, 255, 255)), (fields["password"].x - 200, fields["password"].y + 8))

        if mode == "register":
            screen.blit(font.render("Correo:", True, (255, 255, 255)), (fields["email"].x - 200, fields["email"].y + 8))
            screen.blit(font.render("Nacimiento:", True, (255, 255, 255)), (fields["birthdate"].x - 200, fields["birthdate"].y + 8))

        # Campos
        for key in fields:
            if mode == "login" and key in ["email", "birthdate"]:
                continue
            pygame.draw.rect(screen, (255, 255, 255), fields[key], 2 if active_field == key else 1)

        # Texto
        screen.blit(font.render(input_username, True, (255, 255, 255)), (fields["username"].x + 5, fields["username"].y + 5))
        screen.blit(font.render("*" * len(input_password), True, (255, 255, 255)), (fields["password"].x + 5, fields["password"].y + 5))
        if mode == "register":
            screen.blit(font.render(input_email, True, (255, 255, 255)), (fields["email"].x + 5, fields["email"].y + 5))
            screen.blit(font.render(input_birthdate, True, (255, 255, 255)), (fields["birthdate"].x + 5, fields["birthdate"].y + 5))

        # Mensajes centrados arriba del botón
        if error_message:
            msg_surface = font.render(error_message, True, (255, 100, 100))
            msg_x = button_rect.x + (button_rect.width - msg_surface.get_width()) // 2
            screen.blit(msg_surface, (msg_x, button_rect.y - 45))

        if success_message:
            msg_surface = font.render(success_message, True, (0, 255, 0))
            msg_x = button_rect.x + (button_rect.width - msg_surface.get_width()) // 2
            screen.blit(msg_surface, (msg_x, button_rect.y - 45))

        # Botón
        pygame.draw.rect(screen, (255, 215, 0), button_rect)
        btn_text = "Ingresar" if mode == "login" else "Registrar"
        screen.blit(font.render(btn_text, True, (0, 0, 0)), (button_rect.x + 80, button_rect.y + 5))

        # Link
        link_text = "Crear una cuenta" if mode == "login" else "Regresar"
        screen.blit(font.render(link_text, True, (0, 150, 255)), (link_rect.x + 60, link_rect.y))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None

            elif event.type == pygame.MOUSEBUTTONDOWN:
                for key, rect in fields.items():
                    if rect.collidepoint(event.pos):
                        active_field = key
                if button_rect.collidepoint(event.pos):
                    if mode == "login":
                        user_info = validate_login(input_username, input_password)
                        if user_info:
                            session_data = create_session(user_info)
                            success_message = f"✅ Bienvenido {user_info['name']} ({user_info['email']})"
                            return user_info
                        else:
                            error_message = "❌ Usuario, correo o contraseña incorrectos"
                    else:
                        if not input_username:
                            error_message = "❌ Usuario requerido"
                        elif user_exists(input_username):
                            error_message = "❌ Usuario ya existe"
                        elif not is_valid_email(input_email):
                            error_message = "❌ Correo inválido"
                        elif not is_valid_password(input_password):
                            error_message = "❌ Contraseña muy corta"
                        elif not is_adult(input_birthdate):
                            error_message = "❌ Debes ser mayor de edad"
                        else:
                            register_user(input_email, input_username, input_birthdate, input_password)
                            success_message = f"✅ Usuario registrado: {input_username}"
                            error_message = ""

                elif link_rect.collidepoint(event.pos):
                    mode = "register" if mode == "login" else "login"
                    input_username = input_email = input_password = input_birthdate = ""
                    error_message = success_message = ""

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_TAB:
                    keys = [k for k in fields if mode == "register" or k in ["username", "password"]]
                    idx = keys.index(active_field)
                    active_field = keys[(idx + 1) % len(keys)]
                elif event.key == pygame.K_BACKSPACE:
                    if active_field == "username":
                        input_username = input_username[:-1]
                    elif active_field == "email":
                        input_email = input_email[:-1]
                    elif active_field == "password":
                        input_password = input_password[:-1]
                    elif active_field == "birthdate":
                        input_birthdate = input_birthdate[:-1]
                else:
                    char = event.unicode
                    if active_field == "username":
                        input_username += char
                    elif active_field == "email":
                        input_email += char
                    elif active_field == "password":
                        input_password += char
                    elif active_field == "birthdate":
                        input_birthdate += char

        pygame.display.flip()
        clock.tick(30)
