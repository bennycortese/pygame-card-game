import pygame


class Board:
    """Represents the playing board where cards are placed during battle."""

    def __init__(self, width, height):
        """
        Initialize the board.

        Args:
            width: Width of the game window
            height: Height of the game window
        """
        self.width = width
        self.height = height
        self.player_card = None
        self.ai_card = None

        # Define positions for played cards
        self.player_card_pos = (width // 2 - 200, height // 2 - 95)
        self.ai_card_pos = (width // 2 + 60, height // 2 - 95)

    def place_player_card(self, card):
        """Place the player's card on the board."""
        self.player_card = card
        if card:
            card.face_up = True

    def place_ai_card(self, card):
        """Place the AI's card on the board."""
        self.ai_card = card
        if card:
            card.face_up = True

    def clear(self):
        """Clear all cards from the board."""
        self.player_card = None
        self.ai_card = None

    def has_both_cards(self):
        """Check if both players have played cards."""
        return self.player_card is not None and self.ai_card is not None

    def determine_winner(self):
        """
        Determine the winner of the current round.

        Returns:
            'player' if player wins, 'ai' if AI wins, 'tie' if it's a tie, None if incomplete
        """
        if not self.has_both_cards():
            return None

        if self.player_card.value > self.ai_card.value:
            return 'player'
        elif self.ai_card.value > self.player_card.value:
            return 'ai'
        else:
            return 'tie'

    def draw(self, surface):
        """Draw the board and any cards on it."""
        # Draw background areas for card placement
        player_rect = pygame.Rect(self.player_card_pos[0] - 5, self.player_card_pos[1] - 5, 150, 200)
        ai_rect = pygame.Rect(self.ai_card_pos[0] - 5, self.ai_card_pos[1] - 5, 150, 200)

        # Draw semi-transparent rectangles as card slots
        player_slot = pygame.Surface((150, 200))
        player_slot.set_alpha(100)
        player_slot.fill((50, 100, 200))
        surface.blit(player_slot, (self.player_card_pos[0] - 5, self.player_card_pos[1] - 5))

        ai_slot = pygame.Surface((150, 200))
        ai_slot.set_alpha(100)
        ai_slot.fill((200, 50, 50))
        surface.blit(ai_slot, (self.ai_card_pos[0] - 5, self.ai_card_pos[1] - 5))

        # Draw labels
        font = pygame.font.Font(None, 32)
        player_label = font.render("Your Card", True, (255, 255, 255))
        ai_label = font.render("AI Card", True, (255, 255, 255))

        surface.blit(player_label, (self.player_card_pos[0] - 10, self.player_card_pos[1] - 40))
        surface.blit(ai_label, (self.ai_card_pos[0] + 10, self.ai_card_pos[1] - 40))

        # Draw the cards if they exist
        if self.player_card:
            self.player_card.draw(surface, self.player_card_pos[0], self.player_card_pos[1])

        if self.ai_card:
            self.ai_card.draw(surface, self.ai_card_pos[0], self.ai_card_pos[1])

    def __str__(self):
        return f"Board: Player={self.player_card}, AI={self.ai_card}"
