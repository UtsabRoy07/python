import pygame
import random
from settings import *

class Food:
    def __init__(self, snake_body):
        self.position = (0, 0)
        self.randomize_position(snake_body)
        
    def randomize_position(self, snake_body):
        while True:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            if (x, y) not in snake_body:
                self.position = (x, y)
                break
                
    def draw(self, surface):
        x, y = self.position
        
        center_x = x * TILE_SIZE + TILE_SIZE // 2
        center_y = y * TILE_SIZE + TILE_SIZE // 2
        radius = TILE_SIZE // 2 - 2
        
        # Draw the apple (red circle)
        pygame.draw.circle(surface, RED, (center_x, center_y), radius)
        
        # Draw a darker red border
        pygame.draw.circle(surface, (150, 0, 0), (center_x, center_y), radius, 1)
        
        # Draw a little green leaf on top
        leaf_width = max(4, TILE_SIZE // 5)
        leaf_height = max(6, TILE_SIZE // 3)
        leaf_rect = pygame.Rect(center_x - leaf_width // 2, center_y - radius, leaf_width, leaf_height)
        pygame.draw.ellipse(surface, GREEN, leaf_rect)
