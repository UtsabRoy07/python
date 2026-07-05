import pygame
from settings import *

class Snake:
    def __init__(self):
        self.body = [(GRID_WIDTH // 2, GRID_HEIGHT // 2), 
                     (GRID_WIDTH // 2 - 1, GRID_HEIGHT // 2), 
                     (GRID_WIDTH // 2 - 2, GRID_HEIGHT // 2)]
        self.direction = RIGHT
        self.grow = False
        
    def update(self):
        head_x, head_y = self.body[0]
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)
        
        self.body.insert(0, new_head)
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False
            
    def draw(self, surface):
        for index, segment in enumerate(self.body):
            x, y = segment
            
            # Add a small padding to create gaps between segments
            pad = 2
            rect = pygame.Rect(x * TILE_SIZE + pad, y * TILE_SIZE + pad, 
                               TILE_SIZE - 2*pad, TILE_SIZE - 2*pad)
            
            if index == 0:
                # Draw Head with rounded corners
                pygame.draw.rect(surface, GREEN, rect, border_radius=6)
                
                # Calculate eye positions based on direction
                eye_radius = max(2, TILE_SIZE // 8)
                eye_offset = max(3, TILE_SIZE // 4)
                
                head_center_x = x * TILE_SIZE + TILE_SIZE // 2
                head_center_y = y * TILE_SIZE + TILE_SIZE // 2
                
                if self.direction == UP:
                    eye1 = (head_center_x - eye_offset, head_center_y - eye_offset)
                    eye2 = (head_center_x + eye_offset, head_center_y - eye_offset)
                elif self.direction == DOWN:
                    eye1 = (head_center_x - eye_offset, head_center_y + eye_offset)
                    eye2 = (head_center_x + eye_offset, head_center_y + eye_offset)
                elif self.direction == LEFT:
                    eye1 = (head_center_x - eye_offset, head_center_y - eye_offset)
                    eye2 = (head_center_x - eye_offset, head_center_y + eye_offset)
                else: # RIGHT
                    eye1 = (head_center_x + eye_offset, head_center_y - eye_offset)
                    eye2 = (head_center_x + eye_offset, head_center_y + eye_offset)
                    
                # Draw the eyes
                pygame.draw.circle(surface, BLACK, eye1, eye_radius)
                pygame.draw.circle(surface, BLACK, eye2, eye_radius)
                
            else:
                # Draw Body with slightly smaller size to give a tail-like effect towards the end,
                # or just use rounded corners for all segments.
                # To create a cool gradient, we can adjust the color based on index
                shade = max(50, 200 - (index * 2))  # Darken as it goes back
                body_color = (0, shade, 0)
                
                pygame.draw.rect(surface, body_color, rect, border_radius=4)
            
    def set_direction(self, direction):
        # Prevent moving in the opposite direction directly
        if (direction[0] * -1, direction[1] * -1) != self.direction:
            self.direction = direction
            
    def get_head_position(self):
        return self.body[0]
        
    def check_collision(self):
        head = self.get_head_position()
        
        # Wall collision
        if head[0] < 0 or head[0] >= GRID_WIDTH or head[1] < 0 or head[1] >= GRID_HEIGHT:
            return True
            
        # Self collision (exclude head)
        if head in self.body[1:]:
            return True
            
        return False
