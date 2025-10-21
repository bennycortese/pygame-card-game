import pygame


class Hand:
    """Represents a player's hand of cards."""

    def __init__(self, x, y, spacing=20, is_ai=False):
        """
        Initialize a hand.

        Args:
            x: X position for the hand
            y: Y position for the hand
            spacing: Space between cards
            is_ai: Whether this is an AI player's hand (shows cards face down)
        """
        self.cards = []
        self.x = x
        self.y = y
        self.spacing = spacing
        self.is_ai = is_ai
        self.selected_card = None

    def add_card(self, card):
        """Add a card to the hand."""
        # Set face up/down based on whether this is AI hand
        card.face_up = not self.is_ai
        self.cards.append(card)

    def remove_card(self, card):
        """Remove a card from the hand."""
        if card in self.cards:
            self.cards.remove(card)
            return card
        return None

    def play_card(self, index):
        """
        Play a card from the hand by index.

        Args:
            index: Index of the card to play

        Returns:
            The card that was played, or None if invalid index
        """
        if 0 <= index < len(self.cards):
            return self.cards.pop(index)
        return None

    def get_card_at_position(self, pos):
        """
        Get the card at a given position (if any).

        Args:
            pos: Tuple of (x, y) coordinates

        Returns:
            The card at that position, or None
        """
        # Check cards in reverse order (rightmost first) for proper overlap handling
        for card in reversed(self.cards):
            if card.contains_point(pos):
                return card
        return None

    def draw(self, surface):
        """Draw all cards in the hand."""
        for i, card in enumerate(self.cards):
            # Calculate card position
            card_x = self.x + (i * self.spacing)
            card_y = self.y

            # Draw the card
            card.draw(surface, card_x, card_y)

            # Highlight selected card
            if card == self.selected_card:
                # Draw a border around the selected card
                border_rect = pygame.Rect(card_x - 3, card_y - 3,
                                        card.CARD_WIDTH + 6, card.CARD_HEIGHT + 6)
                pygame.draw.rect(surface, (255, 255, 0), border_rect, 3)

    def select_card(self, card):
        """Select a card (for highlighting)."""
        self.selected_card = card

    def clear_selection(self):
        """Clear the current card selection."""
        self.selected_card = None

    def play_selected_card(self):
        """Play the currently selected card."""
        if self.selected_card:
            card = self.selected_card
            self.remove_card(card)
            self.selected_card = None
            return card
        return None

    def play_random_card(self, available_mana):
        """
        Play a random card that the AI can afford (for AI).

        Args:
            available_mana: Amount of mana available

        Returns:
            The card that was played, or None
        """
        if self.cards:
            import random
            # Get affordable cards
            affordable = [i for i, card in enumerate(self.cards) if card.mana_cost <= available_mana]
            if affordable:
                index = random.choice(affordable)
                return self.play_card(index)
        return None

    def get_affordable_cards(self, available_mana):
        """Get list of cards that can be played with available mana."""
        return [card for card in self.cards if card.mana_cost <= available_mana]

    def can_play_card(self, card, available_mana):
        """Check if a card can be played with available mana."""
        return card in self.cards and card.mana_cost <= available_mana

    def is_empty(self):
        """Check if the hand is empty."""
        return len(self.cards) == 0

    def size(self):
        """Return the number of cards in the hand."""
        return len(self.cards)

    def __len__(self):
        return len(self.cards)

    def __str__(self):
        return f"Hand with {len(self.cards)} cards: {[str(card) for card in self.cards]}"
