import random
import os
from card import Card


class Deck:
    """Represents a deck of playing cards."""

    def __init__(self, cards_dir):
        """
        Initialize a deck of cards.

        Args:
            cards_dir: Path to the directory containing card images
        """
        self.cards_dir = cards_dir
        self.cards = []
        self.back_image_path = os.path.join(cards_dir, 'card_back.png')
        self._create_deck()

    def _create_deck(self):
        """Create a standard 52-card deck."""
        suits = ['hearts', 'diamonds', 'clubs', 'spades']
        ranks = ['02', '03', '04', '05', '06', '07', '08', '09', '10', 'J', 'Q', 'K', 'A']

        for suit in suits:
            for rank in ranks:
                # Build the image filename based on Kenney's naming convention
                image_name = f'card_{suit}_{rank}.png'
                image_path = os.path.join(self.cards_dir, image_name)

                # Create the card
                card = Card(suit, rank, image_path)
                card.load_images(self.cards_dir, self.back_image_path)
                self.cards.append(card)

    def shuffle(self):
        """Shuffle the deck."""
        random.shuffle(self.cards)

    def deal(self, num_cards=1):
        """
        Deal cards from the top of the deck.

        Args:
            num_cards: Number of cards to deal

        Returns:
            A list of Card objects
        """
        if num_cards > len(self.cards):
            num_cards = len(self.cards)

        dealt_cards = []
        for _ in range(num_cards):
            if self.cards:
                dealt_cards.append(self.cards.pop())

        return dealt_cards

    def cards_remaining(self):
        """Return the number of cards remaining in the deck."""
        return len(self.cards)

    def reset(self):
        """Reset the deck to a full 52-card deck and shuffle."""
        self.cards = []
        self._create_deck()
        self.shuffle()

    def __len__(self):
        """Return the number of cards in the deck."""
        return len(self.cards)

    def __str__(self):
        return f"Deck with {len(self.cards)} cards"
