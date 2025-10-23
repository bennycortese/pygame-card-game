import pygame
import sys
import os
from game import Game


def main():
    """Main entry point for the card game."""
    # Initialize Pygame
    pygame.init()
    # more

    # Set up the display
    SCREEN_WIDTH = 1000
    SCREEN_HEIGHT = 700
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("High Card Battle")

    # Set up the clock for frame rate
    clock = pygame.time.Clock()
    FPS = 60

    # Path to card assets (using medium sized cards)
    cards_dir = os.path.join('kenney_playing-cards-pack', 'PNG', 'Cards (large)')

    # Create the game
    game = Game(SCREEN_WIDTH, SCREEN_HEIGHT, cards_dir)

    # Main game loop
    running = True
    while running:
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    game.handle_click(event.pos)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        # Update game state
        game.update()

        # Draw everything
        game.draw(screen)

        # Update the display
        pygame.display.flip()

        # Maintain frame rate
        clock.tick(FPS)

    # Clean up
    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
