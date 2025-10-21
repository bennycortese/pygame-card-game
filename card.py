import pygame
import os


class Card:
    """Represents a single playing card with suit, rank, and visual properties."""

    # Card dimensions
    CARD_WIDTH = 140
    CARD_HEIGHT = 190

    # Card values for comparison
    RANK_VALUES = {
        '02': 2, '03': 3, '04': 4, '05': 5, '06': 6,
        '07': 7, '08': 8, '09': 9, '10': 10,
        'J': 11, 'Q': 12, 'K': 13, 'A': 14
    }

    def __init__(self, suit, rank, asset_path):
        """
        Initialize a card.

        Args:
            suit: The card suit (hearts, diamonds, clubs, spades)
            rank: The card rank (02-10, J, Q, K, A)
            asset_path: Path to the card image
        """
        self.suit = suit
        self.rank = rank
        self.value = self.RANK_VALUES[rank]
        self.asset_path = asset_path
        self.image = None
        self.back_image = None
        self.rect = None
        self.face_up = True

    def load_images(self, cards_dir, back_image_path):
        """Load the card images."""
        try:
            # Load the card face
            self.image = pygame.image.load(self.asset_path)
            self.image = pygame.transform.scale(self.image, (self.CARD_WIDTH, self.CARD_HEIGHT))

            # Load the card back
            self.back_image = pygame.image.load(back_image_path)
            self.back_image = pygame.transform.scale(self.back_image, (self.CARD_WIDTH, self.CARD_HEIGHT))

            # Create rect for positioning
            self.rect = self.image.get_rect()
        except pygame.error as e:
            print(f"Error loading card image: {e}")

    def draw(self, surface, x, y):
        """Draw the card at the specified position."""
        if self.image and self.rect:
            self.rect.x = x
            self.rect.y = y

            # Draw face or back depending on face_up status
            if self.face_up:
                surface.blit(self.image, self.rect)
            else:
                surface.blit(self.back_image, self.rect)

    def contains_point(self, pos):
        """Check if a point (x, y) is within the card's boundaries."""
        if self.rect:
            return self.rect.collidepoint(pos)
        return False

    def __str__(self):
        """String representation of the card."""
        return f"{self.rank} of {self.suit}"

    def __repr__(self):
        return self.__str__()
