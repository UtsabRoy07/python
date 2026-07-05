import pygame
import sys
from settings import *
from snake import Snake
from food import Food

def main():
    # Initialize Pygame
    pygame.init()
    
    # Set up the display
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Classic Snake")
    
    # Clock for controlling FPS
    clock = pygame.time.Clock()
    
    # Game objects
    snake = Snake()
    food = Food(snake.body)
    
    # Score
    score = 0
    font = pygame.font.SysFont("Arial", 24, bold=True)
    
    # Game Loop state
    running = True
    game_over = False
    
    while running:
        # 1. Handle Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN:
                if game_over:
                    if event.key == pygame.K_SPACE:
                        # Reset game
                        snake = Snake()
                        food = Food(snake.body)
                        score = 0
                        game_over = False
                else:
                    if event.key == pygame.K_UP:
                        snake.set_direction(UP)
                    elif event.key == pygame.K_DOWN:
                        snake.set_direction(DOWN)
                    elif event.key == pygame.K_LEFT:
                        snake.set_direction(LEFT)
                    elif event.key == pygame.K_RIGHT:
                        snake.set_direction(RIGHT)
                        
        if not game_over:
            # 2. Update Game State
            snake.update()
            
            # Check collisions
            if snake.check_collision():
                game_over = True
                
            # Check if snake ate food
            if snake.get_head_position() == food.position:
                snake.grow = True
                score += 10
                food.randomize_position(snake.body)
                
        # 3. Draw Everything
        screen.fill(DARK_GRAY)
        
        # Draw grid (optional, can be commented out for a cleaner look)
        for x in range(0, WIDTH, TILE_SIZE):
            pygame.draw.line(screen, (50, 50, 50), (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, TILE_SIZE):
            pygame.draw.line(screen, (50, 50, 50), (0, y), (WIDTH, y))
            
        snake.draw(screen)
        food.draw(screen)
        
        # Draw Score
        score_surface = font.render(f"Score: {score}", True, WHITE)
        screen.blit(score_surface, (10, 10))
        
        if game_over:
            game_over_surface = font.render("GAME OVER - Press SPACE to Restart", True, RED)
            rect = game_over_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            screen.blit(game_over_surface, rect)
            
        # Update Display
        pygame.display.flip()
        
        # Tick the clock
        clock.tick(FPS)
        
    # Quit Pygame
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
