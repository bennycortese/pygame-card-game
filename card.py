import pygame
import os


class CardType:
    """Enum for card types."""
    CREATURE = 'creature'
    SPELL = 'spell'


class Card:
    """Represents a single playing card with game mechanics (mana, attack, health)."""

    # Card dimensions
    CARD_WIDTH = 140
    CARD_HEIGHT = 190

    # Rank to mana cost mapping
    RANK_TO_MANA = {
        '02': 1, '03': 2, '04': 2, '05': 3, '06': 3,
        '07': 4, '08': 4, '09': 5, '10': 5,
        'J': 6, 'Q': 7, 'K': 8, 'A': 9
    }

    # Rank to attack/damage mapping
    RANK_TO_ATTACK = {
        '02': 1, '03': 2, '04': 2, '05': 3, '06': 3,
        '07': 4, '08': 4, '09': 5, '10': 5,
        'J': 4, 'Q': 5, 'K': 6, 'A': 7
    }

    # Rank to health mapping (for creatures)
    RANK_TO_HEALTH = {
        '02': 2, '03': 2, '04': 3, '05': 3, '06': 4,
        '07': 4, '08': 5, '09': 5, '10': 6,
        'J': 5, 'Q': 6, 'K': 7, 'A': 8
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
        self.asset_path = asset_path
        self.image = None
        self.back_image = None
        self.rect = None
        self.face_up = True

        # Determine card type based on suit
        # Hearts/Diamonds = Creatures, Clubs = Damage Spells, Spades = Utility Spells
        if suit in ['hearts', 'diamonds']:
            self.card_type = CardType.CREATURE
            self.attack = self.RANK_TO_ATTACK[rank]
            self.health = self.RANK_TO_HEALTH[rank]
            self.max_health = self.health
            self.can_attack = False  # Summoning sickness
        elif suit == 'clubs':
            self.card_type = CardType.SPELL
            self.spell_type = 'damage'
            self.attack = self.RANK_TO_ATTACK[rank]  # Damage amount
            self.health = 0
            self.max_health = 0
        else:  # spades
            self.card_type = CardType.SPELL
            self.spell_type = 'heal'
            self.attack = self.RANK_TO_ATTACK[rank]  # Heal amount
            self.health = 0
            self.max_health = 0

        self.mana_cost = self.RANK_TO_MANA[rank]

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

    def draw(self, surface, x, y, show_stats=True):
        """Draw the card at the specified position with stats overlay."""
        if self.image and self.rect:
            self.rect.x = x
            self.rect.y = y

            # Draw face or back depending on face_up status
            if self.face_up:
                surface.blit(self.image, self.rect)

                # Draw stats overlay if visible and face up
                if show_stats:
                    self._draw_stats_overlay(surface, x, y)
            else:
                surface.blit(self.back_image, self.rect)

    def _draw_stats_overlay(self, surface, x, y):
        """Draw card stats overlay (mana cost, attack, health)."""
        font_large = pygame.font.Font(None, 32)
        font_small = pygame.font.Font(None, 24)

        # Draw mana cost in top-left corner
        mana_circle = pygame.Surface((35, 35), pygame.SRCALPHA)
        pygame.draw.circle(mana_circle, (100, 150, 255, 230), (17, 17), 17)
        surface.blit(mana_circle, (x + 5, y + 5))
        mana_text = font_large.render(str(self.mana_cost), True, (255, 255, 255))
        mana_rect = mana_text.get_rect(center=(x + 22, y + 22))
        surface.blit(mana_text, mana_rect)

        # Draw attack and health for creatures
        if self.card_type == CardType.CREATURE:
            # Attack (bottom-left)
            attack_circle = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.circle(attack_circle, (255, 100, 100, 230), (16, 16), 16)
            surface.blit(attack_circle, (x + 8, y + self.CARD_HEIGHT - 40))
            attack_text = font_small.render(str(self.attack), True, (255, 255, 255))
            attack_rect = attack_text.get_rect(center=(x + 24, y + self.CARD_HEIGHT - 24))
            surface.blit(attack_text, attack_rect)

            # Health (bottom-right)
            health_circle = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.circle(health_circle, (100, 255, 100, 230), (16, 16), 16)
            surface.blit(health_circle, (x + self.CARD_WIDTH - 40, y + self.CARD_HEIGHT - 40))
            health_text = font_small.render(f"{self.health}/{self.max_health}", True, (255, 255, 255))
            health_rect = health_text.get_rect(center=(x + self.CARD_WIDTH - 24, y + self.CARD_HEIGHT - 24))
            surface.blit(health_text, health_rect)

            # Summoning sickness indicator
            if not self.can_attack:
                sick_overlay = pygame.Surface((self.CARD_WIDTH, self.CARD_HEIGHT), pygame.SRCALPHA)
                sick_overlay.fill((100, 100, 100, 100))
                surface.blit(sick_overlay, (x, y))
                zzz_text = font_large.render("ZZZ", True, (255, 255, 255))
                zzz_rect = zzz_text.get_rect(center=(x + self.CARD_WIDTH // 2, y + self.CARD_HEIGHT // 2))
                surface.blit(zzz_text, zzz_rect)

        # Draw spell effect for spells
        elif self.card_type == CardType.SPELL:
            spell_icon = "💥" if self.spell_type == 'damage' else "💚"
            spell_text = font_large.render(f"{spell_icon} {self.attack}", True, (255, 255, 255))

            # Draw spell damage/heal at bottom center
            damage_bg = pygame.Surface((80, 30), pygame.SRCALPHA)
            if self.spell_type == 'damage':
                pygame.draw.rect(damage_bg, (255, 100, 100, 230), (0, 0, 80, 30), border_radius=5)
            else:
                pygame.draw.rect(damage_bg, (100, 255, 100, 230), (0, 0, 80, 30), border_radius=5)
            surface.blit(damage_bg, (x + self.CARD_WIDTH // 2 - 40, y + self.CARD_HEIGHT - 35))

            value_text = font_small.render(str(self.attack), True, (255, 255, 255))
            value_rect = value_text.get_rect(center=(x + self.CARD_WIDTH // 2, y + self.CARD_HEIGHT - 20))
            surface.blit(value_text, value_rect)

    def take_damage(self, amount):
        """Reduce creature health by damage amount."""
        if self.card_type == CardType.CREATURE:
            self.health -= amount
            return self.health <= 0  # Return True if creature dies
        return False

    def heal(self, amount):
        """Heal creature (up to max health)."""
        if self.card_type == CardType.CREATURE:
            self.health = min(self.health + amount, self.max_health)

    def enable_attack(self):
        """Remove summoning sickness."""
        self.can_attack = True

    def is_creature(self):
        """Check if this is a creature card."""
        return self.card_type == CardType.CREATURE

    def is_spell(self):
        """Check if this is a spell card."""
        return self.card_type == CardType.SPELL

    def contains_point(self, pos):
        """Check if a point (x, y) is within the card's boundaries."""
        if self.rect:
            return self.rect.collidepoint(pos)
        return False

    def __str__(self):
        """String representation of the card."""
        if self.card_type == CardType.CREATURE:
            return f"{self.rank} of {self.suit} (Creature {self.attack}/{self.health}, Cost: {self.mana_cost})"
        else:
            return f"{self.rank} of {self.suit} (Spell {self.spell_type}, Cost: {self.mana_cost})"

    def __repr__(self):
        return self.__str__()
