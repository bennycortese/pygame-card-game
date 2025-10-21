import pygame
import time
from deck import Deck
from hand import Hand
from board import Board
from card import CardType


class GameState:
    """Enum for game states."""
    MENU = 'menu'
    PLAYER_TURN = 'player_turn'
    COMBAT_PHASE = 'combat_phase'
    AI_TURN = 'ai_turn'
    GAME_OVER = 'game_over'


class Game:
    """Main game logic and state management for the TCG."""

    def __init__(self, screen_width, screen_height, cards_dir):
        """
        Initialize the game.

        Args:
            screen_width: Width of the game window
            screen_height: Height of the game window
            cards_dir: Path to the card assets directory
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.cards_dir = cards_dir

        # Initialize game components
        self.deck = Deck(cards_dir)
        self.board = Board(screen_width, screen_height)

        # Create hands for player and AI
        player_hand_x = 50
        player_hand_y = screen_height - 220
        self.player_hand = Hand(player_hand_x, player_hand_y, spacing=160, is_ai=False)

        ai_hand_x = 50
        ai_hand_y = 20
        self.ai_hand = Hand(ai_hand_x, ai_hand_y, spacing=160, is_ai=True)

        # Game state
        self.state = GameState.MENU
        self.turn_number = 1

        # Mana system
        self.player_mana = 1
        self.player_max_mana = 1
        self.ai_mana = 1
        self.ai_max_mana = 1
        self.max_max_mana = 10

        # Combat state
        self.selected_attacker = None
        self.message = ""
        self.message_time = 0

        # Buttons
        self.end_turn_button = pygame.Rect(screen_width - 180, screen_height // 2 - 30, 160, 60)

        # Font
        self.font_large = pygame.font.Font(None, 64)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)
        self.font_tiny = pygame.font.Font(None, 24)

    def start_game(self):
        """Start a new game."""
        self.deck.reset()
        self.turn_number = 1
        self.player_mana = 1
        self.player_max_mana = 1
        self.ai_mana = 1
        self.ai_max_mana = 1

        # Reset board
        self.board = Board(self.screen_width, self.screen_height)

        # Deal starting hands (5 cards each)
        self.player_hand.cards = []
        self.ai_hand.cards = []

        for card in self.deck.deal(5):
            self.player_hand.add_card(card)

        for card in self.deck.deal(5):
            self.ai_hand.add_card(card)

        self.state = GameState.PLAYER_TURN
        self.show_message("Your turn! Play cards and attack.")

    def start_player_turn(self):
        """Start the player's turn."""
        self.state = GameState.PLAYER_TURN

        # Increment mana
        self.player_max_mana = min(self.player_max_mana + 1, self.max_max_mana)
        self.player_mana = self.player_max_mana

        # Draw a card
        drawn = self.deck.deal(1)
        if drawn:
            self.player_hand.add_card(drawn[0])

        # Enable creatures to attack
        self.board.enable_player_creatures_attack()

        # Clear selections
        self.board.clear_selection()
        self.player_hand.clear_selection()

        self.show_message(f"Turn {self.turn_number} - Your turn!")

    def start_ai_turn(self):
        """Start the AI's turn."""
        self.state = GameState.AI_TURN

        # Increment mana
        self.ai_max_mana = min(self.ai_max_mana + 1, self.max_max_mana)
        self.ai_mana = self.ai_max_mana

        # Draw a card
        drawn = self.deck.deal(1)
        if drawn:
            self.ai_hand.add_card(drawn[0])

        # Enable creatures to attack
        self.board.enable_ai_creatures_attack()

        # Schedule AI actions
        self.ai_action_time = time.time() + 0.5
        self.ai_phase = 'play_cards'

    def handle_click(self, pos):
        """Handle mouse click events."""
        if self.state == GameState.MENU:
            self.start_game()

        elif self.state == GameState.PLAYER_TURN:
            # Check end turn button
            if self.end_turn_button.collidepoint(pos):
                self.end_player_turn()
                return

            # Check if clicking on hand card
            card = self.player_hand.get_card_at_position(pos)
            if card:
                self.play_card_from_hand(card)
                return

            # Check if clicking on battlefield creature
            creature, owner = self.board.get_creature_at_position(pos)
            if creature and owner == 'player':
                # Select for attack
                if creature.can_attack:
                    self.selected_attacker = creature
                    self.board.select_attacker(creature)
                    self.show_message("Select target (AI creature or AI health bar)")
                else:
                    self.show_message("This creature has summoning sickness!")
            elif creature and owner == 'ai' and self.selected_attacker:
                # Attack enemy creature
                success, msg = self.board.execute_attack(self.selected_attacker, creature)
                self.show_message(msg)
                self.selected_attacker = None
                self.board.clear_selection()
                self.check_game_over()
            elif self.selected_attacker and self._is_ai_health_bar_clicked(pos):
                # Direct attack on AI
                success, msg = self.board.execute_attack(self.selected_attacker, 'ai')
                self.show_message(msg)
                self.selected_attacker = None
                self.board.clear_selection()
                self.check_game_over()

        elif self.state == GameState.GAME_OVER:
            self.start_game()

    def play_card_from_hand(self, card):
        """Play a card from the player's hand."""
        # Check if player has enough mana
        if card.mana_cost > self.player_mana:
            self.show_message(f"Not enough mana! Need {card.mana_cost}, have {self.player_mana}")
            return

        # Play the card
        if card.is_creature():
            if len(self.board.player_creatures) >= self.board.max_creatures:
                self.show_message("Battlefield is full!")
                return

            self.player_hand.remove_card(card)
            self.board.add_player_creature(card)
            self.player_mana -= card.mana_cost
            self.show_message(f"Summoned {card.rank} of {card.suit}!")

        elif card.is_spell():
            self.player_hand.remove_card(card)
            self.player_mana -= card.mana_cost

            if card.spell_type == 'damage':
                # Damage AI
                self.board.damage_ai(card.attack)
                self.show_message(f"Dealt {card.attack} damage to AI!")
            else:  # heal
                # Heal player
                self.board.heal_player(card.attack)
                self.show_message(f"Healed {card.attack} health!")

            self.check_game_over()

    def end_player_turn(self):
        """End the player's turn and start AI turn."""
        self.board.clear_selection()
        self.player_hand.clear_selection()
        self.selected_attacker = None
        self.turn_number += 1
        self.start_ai_turn()

    def update(self):
        """Update game state."""
        if self.state == GameState.AI_TURN:
            if hasattr(self, 'ai_action_time') and time.time() >= self.ai_action_time:
                if self.ai_phase == 'play_cards':
                    # AI plays a card
                    played = False
                    card = self.ai_hand.play_random_card(self.ai_mana)
                    if card:
                        if card.is_creature():
                            if len(self.board.ai_creatures) < self.board.max_creatures:
                                self.board.add_ai_creature(card)
                                self.ai_mana -= card.mana_cost
                                played = True
                                self.show_message(f"AI summoned a creature!")
                        elif card.is_spell():
                            self.ai_mana -= card.mana_cost
                            if card.spell_type == 'damage':
                                self.board.damage_player(card.attack)
                                self.show_message(f"AI cast spell for {card.attack} damage!")
                            else:
                                self.board.heal_ai(card.attack)
                                self.show_message(f"AI healed {card.attack} health!")
                            played = True
                            self.check_game_over()

                    if played and self.ai_mana > 0:
                        # Try to play another card
                        self.ai_action_time = time.time() + 0.8
                    else:
                        # Move to attack phase
                        self.ai_phase = 'attack'
                        self.ai_action_time = time.time() + 1.0

                elif self.ai_phase == 'attack':
                    # AI attacks with creatures
                    attacked = False
                    for creature in self.board.ai_creatures:
                        if creature.can_attack:
                            # Simple AI: attack player directly if no blockers, otherwise attack random blocker
                            if self.board.player_creatures:
                                import random
                                target = random.choice(self.board.player_creatures)
                                success, msg = self.board.execute_attack(creature, target)
                            else:
                                success, msg = self.board.execute_attack(creature, 'player')
                            attacked = True
                            break

                    if attacked:
                        self.ai_action_time = time.time() + 1.0
                        self.check_game_over()
                    else:
                        # End AI turn
                        self.ai_phase = 'done'
                        delattr(self, 'ai_action_time')
                        delattr(self, 'ai_phase')
                        self.start_player_turn()

    def check_game_over(self):
        """Check if the game is over."""
        if self.board.player_health <= 0:
            self.state = GameState.GAME_OVER
            self.winner_message = "AI WINS!"
        elif self.board.ai_health <= 0:
            self.state = GameState.GAME_OVER
            self.winner_message = "YOU WIN!"

    def show_message(self, message):
        """Display a temporary message."""
        self.message = message
        self.message_time = time.time() + 3.0

    def _is_ai_health_bar_clicked(self, pos):
        """Check if AI health bar was clicked."""
        bar_rect = pygame.Rect(20, 20, 200, 50)
        return bar_rect.collidepoint(pos)

    def draw(self, surface):
        """Draw the game."""
        # Clear screen
        surface.fill((20, 80, 40))  # Dark green background

        if self.state == GameState.MENU:
            self.draw_menu(surface)
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over(surface)
        else:
            # Draw game elements
            self.board.draw(surface)
            self.player_hand.draw(surface)
            self.ai_hand.draw(surface)
            self.draw_ui(surface)
            self.draw_message(surface)

    def draw_ui(self, surface):
        """Draw the UI elements."""
        # Draw mana
        mana_text = self.font_medium.render(f"Mana: {self.player_mana}/{self.player_max_mana}", True, (100, 200, 255))
        surface.blit(mana_text, (self.screen_width - 250, self.screen_height - 50))

        # Draw turn counter
        turn_text = self.font_small.render(f"Turn {self.turn_number}", True, (255, 255, 255))
        surface.blit(turn_text, (self.screen_width // 2 - 50, self.screen_height - 50))

        # Draw end turn button
        if self.state == GameState.PLAYER_TURN:
            button_color = (100, 200, 100) if self.end_turn_button.collidepoint(pygame.mouse.get_pos()) else (50, 150, 50)
            pygame.draw.rect(surface, button_color, self.end_turn_button, border_radius=10)
            pygame.draw.rect(surface, (255, 255, 255), self.end_turn_button, 3, border_radius=10)
            button_text = self.font_small.render("End Turn", True, (255, 255, 255))
            button_rect = button_text.get_rect(center=self.end_turn_button.center)
            surface.blit(button_text, button_rect)

        # Draw AI turn indicator
        if self.state == GameState.AI_TURN:
            ai_text = self.font_large.render("AI TURN", True, (255, 100, 100))
            ai_rect = ai_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))

            # Draw semi-transparent background
            bg = pygame.Surface((300, 80), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 150))
            surface.blit(bg, (self.screen_width // 2 - 150, self.screen_height // 2 - 40))
            surface.blit(ai_text, ai_rect)

    def draw_message(self, surface):
        """Draw temporary message."""
        if self.message and time.time() < self.message_time:
            msg_text = self.font_small.render(self.message, True, (255, 255, 0))
            msg_rect = msg_text.get_rect(center=(self.screen_width // 2, self.screen_height - 380))

            # Draw background
            bg = pygame.Surface((msg_rect.width + 20, msg_rect.height + 10), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 180))
            surface.blit(bg, (msg_rect.x - 10, msg_rect.y - 5))
            surface.blit(msg_text, msg_rect)

    def draw_menu(self, surface):
        """Draw the main menu."""
        title = self.font_large.render("BATTLE CARDS", True, (255, 255, 255))
        title_rect = title.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 150))
        surface.blit(title, title_rect)

        subtitle = self.font_medium.render("A Card Battle Game", True, (200, 200, 200))
        subtitle_rect = subtitle.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 100))
        surface.blit(subtitle, subtitle_rect)

        instruction = self.font_medium.render("Click to start", True, (255, 255, 255))
        instruction_rect = instruction.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
        surface.blit(instruction, instruction_rect)

        rules = [
            "Rules:",
            "- Start with 20 health, reduce enemy to 0",
            "- Gain +1 max mana each turn",
            "- Hearts/Diamonds = Creatures (attack/health)",
            "- Clubs = Damage spells, Spades = Heal spells",
            "- Creatures have summoning sickness (can't attack first turn)",
            "- Click cards to play, click creatures to attack"
        ]

        y_offset = self.screen_height // 2 + 70
        for rule in rules:
            rule_text = self.font_tiny.render(rule, True, (255, 255, 255))
            rule_rect = rule_text.get_rect(center=(self.screen_width // 2, y_offset))
            surface.blit(rule_text, rule_rect)
            y_offset += 30

    def draw_game_over(self, surface):
        """Draw the game over screen."""
        title = self.font_large.render("GAME OVER", True, (255, 255, 255))
        title_rect = title.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 100))
        surface.blit(title, title_rect)

        winner = self.font_medium.render(self.winner_message, True, (255, 255, 0))
        winner_rect = winner.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
        surface.blit(winner, winner_rect)

        score = self.font_small.render(
            f"Final: You {self.board.player_health} HP | AI {self.board.ai_health} HP",
            True, (255, 255, 255)
        )
        score_rect = score.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 60))
        surface.blit(score, score_rect)

        restart = self.font_small.render("Click to play again", True, (255, 255, 255))
        restart_rect = restart.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 120))
        surface.blit(restart, restart_rect)
