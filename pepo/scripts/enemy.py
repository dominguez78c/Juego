import pygame
import os
import random

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, character_name="enemy"):
        super().__init__()
        self.character = character_name.lower().replace(" ", "_")
        self.health = 100
        self.animations = {}
        self.load_sprites()
        self.image = self.animations.get("idle", self.create_placeholder())
        self.rect = self.image.get_rect(topleft=(x, y))
        self.last_attack_time = 0  # ⏱️ Cooldown de ataque
        self.attack_duration = 800  # ⏱️ Duración de animación de ataque
        self.attack_animation_start = 0  # ⏱️ Marca de inicio de animación
        print(f"😈 Enemigo creado: {self.character}")

    def load_sprites(self):
        base_path = os.path.join("assets", "characters", self.character)
        actions = ["idle", "punch", "kick"]
        target_size = (100, 150)

        for action in actions:
            path = os.path.join(base_path, f"{action}.png")
            if os.path.exists(path):
                try:
                    sprite = pygame.image.load(path)
                    sprite = pygame.transform.scale(sprite, target_size)
                    self.animations[action] = sprite
                    print(f"✅ Sprite enemigo cargado: {path}")
                except Exception as e:
                    print(f"⚠️ Error al cargar {path}: {e}")
                    self.animations[action] = self.create_placeholder()
            else:
                self.animations[action] = self.create_placeholder()
                print(f"🟥 Sprite faltante: {action} para {self.character}")

    def create_placeholder(self):
        surface = pygame.Surface((100, 150))
        surface.fill((0, 255, 0))  # Verde para distinguir al enemigo
        return surface

    def punch(self):
        self.image = self.animations.get("punch", self.image)
        print("😈 Enemigo lanzó un golpe")

    def kick(self):
        self.image = self.animations.get("kick", self.image)
        print("😈 Enemigo lanzó una patada")

    def idle(self):
        self.image = self.animations.get("idle", self.image)

    def update(self, player):
        current_time = pygame.time.get_ticks()

        # Restaurar a idle después de la animación
        if current_time - self.attack_animation_start > self.attack_duration:
            self.idle()

        # Movimiento hacia el jugador si no está colisionando
        if not self.rect.colliderect(player.rect):
            if self.rect.x < player.rect.x:
                self.rect.x += 1
            elif self.rect.x > player.rect.x:
                self.rect.x -= 1

            if self.rect.y < player.rect.y:
                self.rect.y += 1
            elif self.rect.y > player.rect.y:
                self.rect.y -= 1

        # Ataque con cooldown
        if self.rect.colliderect(player.rect):
            distance_x = abs(self.rect.centerx - player.rect.centerx)
            distance_y = abs(self.rect.centery - player.rect.centery)
            if distance_x < 60 and distance_y < 60:  # Ajusta el rango según lo que consideres "cerca"
                if current_time - self.last_attack_time > 1000:
                    attack_type = random.choice(["punch", "kick"])
                    if attack_type == "punch":
                        self.punch()
                        player.health -= 9
                    else:
                        self.kick()
                        player.health -= 9
                    self.last_attack_time = current_time
                    self.attack_animation_start = current_time
                    print(f"💢 Enemigo usó {attack_type}. Vida del jugador: {player.health}")