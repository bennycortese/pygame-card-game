import pygame
from card import CardType


class Board:
    """Represents the battlefield where creatures fight."""

    def __init__(self, width, height):
        """
        Initialize the board.

        Args:
            width: Width of the game window
            height: Height of the game window
        """
        self.width = width
        self.height = height

        # Battlefield - list of creatures for each player (max 5 each)
        self.player_creatures = []
        self.ai_creatures = []
        self.max_creatures = 5

        # Player health
        self.player_health = 20
        self.ai_health = 20
        self.max_health = 20

        # Combat selection
        self.selected_attacker = None
        self.selected_target = None

        # Battlefield positions
        self.player_battlefield_y = height - 300
        self.ai_battlefield_y = 100
        self.battlefield_start_x = 150
        self.creature_spacing = 160

    def add_player_creature(self, card):
        """Add a creature to the player's battlefield."""
        if card.is_creature() and len(self.player_creatures) < self.max_creatures:
            card.face_up = True
            card.can_attack = False  # Summoning sickness
            self.player_creatures.append(card)
            return True
        return False

    def add_ai_creature(self, card):
        """Add a creature to the AI's battlefield."""
        if card.is_creature() and len(self.ai_creatures) < self.max_creatures:
            card.face_up = True
            card.can_attack = False  # Summoning sickness
            self.ai_creatures.append(card)
            return True
        return False

    def remove_dead_creatures(self):
        """Remove creatures with 0 or less health."""
        self.player_creatures = [c for c in self.player_creatures if c.health > 0]
        self.ai_creatures = [c for c in self.ai_creatures if c.health > 0]

    def get_creature_at_position(self, pos):
        """Get the creature at a given position."""
        # Check player creatures
        for i, creature in enumerate(self.player_creatures):
            x = self.battlefield_start_x + (i * self.creature_spacing)
            y = self.player_battlefield_y
            if creature.rect and creature.rect.collidepoint(pos):
                return creature, 'player'

        # Check AI creatures
        for i, creature in enumerate(self.ai_creatures):
            x = self.battlefield_start_x + (i * self.creature_spacing)
            y = self.ai_battlefield_y
            if creature.rect and creature.rect.collidepoint(pos):
                return creature, 'ai'

        return None, None

    def damage_player(self, amount):
        """Deal damage to the player."""
        self.player_health -= amount
        return self.player_health <= 0

    def damage_ai(self, amount):
        """Deal damage to the AI."""
        self.ai_health -= amount
        return self.ai_health <= 0

    def heal_player(self, amount):
        """Heal the player."""
        self.player_health = min(self.player_health + amount, self.max_health)

    def heal_ai(self, amount):
        """Heal the AI."""
        self.ai_health = min(self.ai_health + amount, self.max_health)

    def enable_player_creatures_attack(self):
        """Enable all player creatures to attack (remove summoning sickness)."""
        for creature in self.player_creatures:
            creature.enable_attack()

    def enable_ai_creatures_attack(self):
        """Enable all AI creatures to attack (remove summoning sickness)."""
        for creature in self.ai_creatures:
            creature.enable_attack()

    def select_attacker(self, creature):
        """Select a creature to attack with."""
        self.selected_attacker = creature

    def clear_selection(self):
        """Clear combat selections."""
        self.selected_attacker = None
        self.selected_target = None

    def execute_attack(self, attacker, target):
        """
        Execute an attack between two creatures or on a player.

        Args:
            attacker: The attacking creature
            target: The target (creature, 'player', or 'ai')

        Returns:
            Tuple of (success, message)
        """
        if not attacker.can_attack:
            return False, "Creature has summoning sickness!"

        if target == 'ai':
            # Direct attack on AI
            self.damage_ai(attacker.attack)
            attacker.can_attack = False
            return True, f"Dealt {attacker.attack} damage to AI!"

        elif target == 'player':
            # AI creature attacking player
            self.damage_player(attacker.attack)
            attacker.can_attack = False
            return True, f"AI dealt {attacker.attack} damage to you!"

        elif target and hasattr(target, 'is_creature') and target.is_creature():
            # Creature vs creature combat
            target.take_damage(attacker.attack)
            attacker.take_damage(target.attack)
            attacker.can_attack = False

            message = f"Combat! {attacker.attack} vs {target.attack}"
            self.remove_dead_creatures()
            return True, message

        return False, "Invalid target!"

    def draw(self, surface):
        """Draw the battlefield."""
        # Draw health bars
        self._draw_health_bars(surface)

        # Draw battlefield zones
        self._draw_battlefield_zones(surface)

        # Draw creatures
        self._draw_creatures(surface)

    def _draw_health_bars(self, surface):
        """Draw player and AI health bars."""
        font = pygame.font.Font(None, 36)

        # Player health (bottom left)
        player_health_text = font.render(f"Your Health: {self.player_health}/{self.max_health}", True, (255, 255, 255))
        surface.blit(player_health_text, (20, self.height - 50))

        # Health bar
        bar_width = 200
        bar_height = 20
        health_ratio = max(0, self.player_health / self.max_health)
        pygame.draw.rect(surface, (100, 100, 100), (20, self.height - 25, bar_width, bar_height))
        pygame.draw.rect(surface, (50, 200, 50), (20, self.height - 25, int(bar_width * health_ratio), bar_height))

        # AI health (top left)
        ai_health_text = font.render(f"AI Health: {self.ai_health}/{self.max_health}", True, (255, 255, 255))
        surface.blit(ai_health_text, (20, 20))

        # Health bar
        pygame.draw.rect(surface, (100, 100, 100), (20, 50, bar_width, bar_height))
        pygame.draw.rect(surface, (200, 50, 50), (20, 50, int(bar_width * health_ratio), bar_height))

    def _draw_battlefield_zones(self, surface):
        """Draw the battlefield zones."""
        font = pygame.font.Font(None, 28)

        # AI battlefield label
        ai_label = font.render("AI Battlefield", True, (255, 200, 200))
        surface.blit(ai_label, (self.battlefield_start_x, self.ai_battlefield_y - 30))

        # Player battlefield label
        player_label = font.render("Your Battlefield", True, (200, 200, 255))
        surface.blit(player_label, (self.battlefield_start_x, self.player_battlefield_y - 30))

        # Draw creature slots
        for i in range(self.max_creatures):
            x = self.battlefield_start_x + (i * self.creature_spacing)

            # Player slots
            slot_rect = pygame.Rect(x - 5, self.player_battlefield_y - 5, 150, 200)
            pygame.draw.rect(surface, (100, 100, 200), slot_rect, 2)

            # AI slots
            slot_rect = pygame.Rect(x - 5, self.ai_battlefield_y - 5, 150, 200)
            pygame.draw.rect(surface, (200, 100, 100), slot_rect, 2)

    def _draw_creatures(self, surface):
        """Draw all creatures on the battlefield."""
        # Draw player creatures
        for i, creature in enumerate(self.player_creatures):
            x = self.battlefield_start_x + (i * self.creature_spacing)
            y = self.player_battlefield_y
            creature.draw(surface, x, y)

            # Highlight selected attacker
            if creature == self.selected_attacker:
                border_rect = pygame.Rect(x - 5, y - 5, creature.CARD_WIDTH + 10, creature.CARD_HEIGHT + 10)
                pygame.draw.rect(surface, (255, 255, 0), border_rect, 4)

        # Draw AI creatures
        for i, creature in enumerate(self.ai_creatures):
            x = self.battlefield_start_x + (i * self.creature_spacing)
            y = self.ai_battlefield_y
            creature.draw(surface, x, y)

            # Highlight selected target
            if creature == self.selected_target:
                border_rect = pygame.Rect(x - 5, y - 5, creature.CARD_WIDTH + 10, creature.CARD_HEIGHT + 10)
                pygame.draw.rect(surface, (255, 0, 0), border_rect, 4)

    def __str__(self):
        return f"Board: Player HP={self.player_health}, AI HP={self.ai_health}, Creatures: P={len(self.player_creatures)}, AI={len(self.ai_creatures)}"
