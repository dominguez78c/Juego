import pygame
import os

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, character_name):
        super().__init__()
        self.character = character_name.lower().replace(" ", "_")
        self.animations = {}
        self.health = 100
        self.energy = 50
        self.last_attack_time = 0  # ⏱️ Cooldown de ataque
        self.attack_duration =  300  # milisegundos
        self.attack_animation_start = 0
        self.current_action = "idle"


        print(f"🧍‍♂️ Cargando personaje: {self.character}")
        self.load_sprites()
        self.image = self.animations.get("idle", self.create_placeholder())
        self.rect = self.image.get_rect(topleft=(x, y))

    def load_sprites(self):
        base_path = os.path.join("assets", "characters", self.character)
        actions = ["idle", "punch", "kick"]
        target_size = (100, 150)

        for action in actions:
            loaded = False
            for ext in [".png", ".jpg"]:
                path = os.path.join(base_path, f"{action}{ext}")
                if os.path.exists(path):
                    try:
                        sprite = pygame.image.load(path)
                        sprite = pygame.transform.scale(sprite, target_size)
                        self.animations[action] = sprite
                        print(f"✅ Sprite cargado y escalado: {path}")
                        loaded = True
                        break
                    except Exception as e:
                        print(f"⚠️ Error al cargar {path}: {e}")
            if not loaded:
                print(f"🟥 Sprite faltante: {action} para {self.character}")
                self.animations[action] = self.create_placeholder()

    def create_placeholder(self):
        surface = pygame.Surface((100, 150))
        surface.fill((255, 0, 0))  # Rojo para indicar error visual
        return surface

    def punch(self):
        self.image = self.animations.get("punch", self.image)
        self.energy += 9
        print(f"👊 Punch ejecutado. Energía: {self.energy}")

    def kick(self):
        self.image = self.animations.get("kick", self.image)
        self.energy += 10
        print(f"🦵 Kick ejecutado. Energía: {self.energy}")

    def idle(self):
        self.image = self.animations.get("idle", self.image)

    def special(self):
        if self.energy >= 30:
            print("💥 ¡Especial activado!")
            self.energy -= 30
        else:
            print("⚠️ No hay suficiente energía para especial.")
