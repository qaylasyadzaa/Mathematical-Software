import pygame.sprite

import assets
import configs
from layer import Layer


class GameOverMessage(pygame.sprite.Sprite):
    def __init__(self, *groups):
        self._layer = Layer.UI
        super().__init__(*groups)

        gameover_img = assets.get_sprite("gameover")

        font = pygame.font.SysFont(None, 16)
        hint_img = font.render("Press ESC to restart", True, (255, 255, 255))

        width = max(gameover_img.get_width(), hint_img.get_width())
        height = gameover_img.get_height() + 10 + hint_img.get_height()

        self.image = pygame.surface.Surface((width, height), pygame.SRCALPHA)
        self.image.blit(gameover_img, ((width - gameover_img.get_width()) / 2, 0))
        self.image.blit(hint_img, ((width - hint_img.get_width()) / 2, gameover_img.get_height() + 10))

        self.rect = self.image.get_rect(center=(configs.SCREEN_WIDTH / 2, configs.SCREEN_HEIGHT / 2))
