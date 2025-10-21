import pygame
import time
from deck import Deck
from hand import Hand
from board import Board


class GameState:
    """Enum for game states."""
    MENU = 'menu'
    DEALING = 'dealing'
    PLAYER_TURN = 'player_turn'
    AI_TURN = 'ai_turn'
    ROUND_RESULT = 'round_result'
    GAME_OVER = 'game_over'


class Game:
    """Main game logic and state management."""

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
        self.player_score = 0
        self.ai_score = 0
        self.rounds_to_win = 3
        self.current_round = 1

        # Timing variables
        self.result_display_time = 0
        self.result_message = ""
        self.winner_message = ""

        # Font
        self.font_large = pygame.font.Font(None, 64)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)

    def start_game(self):
        """Start a new game."""
        self.deck.reset()
        self.player_score = 0
        self.ai_score = 0
        self.current_round = 1
        self.state = GameState.DEALING
        self.deal_cards()

    def deal_cards(self):
        """Deal cards to both players."""
        # Clear existing hands
        self.player_hand.cards = []
        self.ai_hand.cards = []

        # Deal 5 cards to each player
        for card in self.deck.deal(5):
            self.player_hand.add_card(card)

        for card in self.deck.deal(5):
            self.ai_hand.add_card(card)

        self.state = GameState.PLAYER_TURN

    def handle_click(self, pos):
        """
        Handle mouse click events.

        Args:
            pos: Tuple of (x, y) coordinates
        """
        if self.state == GameState.MENU:
            # Check if start button is clicked
            # For now, any click starts the game
            self.start_game()

        elif self.state == GameState.PLAYER_TURN:
            # Check if a card was clicked
            card = self.player_hand.get_card_at_position(pos)
            if card:
                self.player_hand.select_card(card)
                # Play the selected card
                played_card = self.player_hand.play_selected_card()
                if played_card:
                    self.board.place_player_card(played_card)
                    self.state = GameState.AI_TURN
                    # AI plays after a short delay
                    self.ai_play_time = time.time() + 1.0

        elif self.state == GameState.GAME_OVER:
            # Any click restarts the game
            self.start_game()

    def update(self):
        """Update game state."""
        if self.state == GameState.AI_TURN:
            # AI plays after a delay
            if hasattr(self, 'ai_play_time') and time.time() >= self.ai_play_time:
                ai_card = self.ai_hand.play_random_card()
                if ai_card:
                    self.board.place_ai_card(ai_card)
                    self.evaluate_round()
                    delattr(self, 'ai_play_time')

        elif self.state == GameState.ROUND_RESULT:
            # Display result for 2 seconds
            if time.time() >= self.result_display_time:
                self.board.clear()
                self.current_round += 1

                # Check for game over
                if self.player_score >= self.rounds_to_win:
                    self.state = GameState.GAME_OVER
                    self.winner_message = "YOU WIN THE GAME!"
                elif self.ai_score >= self.rounds_to_win:
                    self.state = GameState.GAME_OVER
                    self.winner_message = "AI WINS THE GAME!"
                elif self.player_hand.is_empty():
                    # All cards played, determine final winner
                    if self.player_score > self.ai_score:
                        self.winner_message = "YOU WIN THE GAME!"
                    elif self.ai_score > self.player_score:
                        self.winner_message = "AI WINS THE GAME!"
                    else:
                        self.winner_message = "IT'S A TIE!"
                    self.state = GameState.GAME_OVER
                else:
                    self.state = GameState.PLAYER_TURN

    def evaluate_round(self):
        """Evaluate the current round and update scores."""
        winner = self.board.determine_winner()

        if winner == 'player':
            self.player_score += 1
            self.result_message = "You Win This Round!"
        elif winner == 'ai':
            self.ai_score += 1
            self.result_message = "AI Wins This Round!"
        else:
            self.result_message = "It's a Tie!"

        self.state = GameState.ROUND_RESULT
        self.result_display_time = time.time() + 2.0

    def draw(self, surface):
        """
        Draw the game.

        Args:
            surface: Pygame surface to draw on
        """
        # Clear screen
        surface.fill((34, 139, 34))  # Green background

        if self.state == GameState.MENU:
            self.draw_menu(surface)
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over(surface)
        else:
            # Draw game elements
            self.draw_score(surface)
            self.board.draw(surface)
            self.player_hand.draw(surface)
            self.ai_hand.draw(surface)

            # Draw instructions
            if self.state == GameState.PLAYER_TURN:
                instruction = self.font_small.render("Click a card to play", True, (255, 255, 255))
                surface.blit(instruction, (self.screen_width // 2 - 120, self.screen_height - 50))

            # Draw round result
            if self.state == GameState.ROUND_RESULT:
                result_text = self.font_medium.render(self.result_message, True, (255, 255, 0))
                result_rect = result_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 150))
                surface.blit(result_text, result_rect)

    def draw_menu(self, surface):
        """Draw the main menu."""
        title = self.font_large.render("HIGH CARD BATTLE", True, (255, 255, 255))
        title_rect = title.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 100))
        surface.blit(title, title_rect)

        instruction = self.font_medium.render("Click anywhere to start", True, (255, 255, 255))
        instruction_rect = instruction.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
        surface.blit(instruction, instruction_rect)

        rules = [
            "Rules:",
            "- Each player gets 5 cards",
            "- Click a card to play it",
            "- Higher card wins the round",
            "- First to 3 wins takes the game!"
        ]

        y_offset = self.screen_height // 2 + 80
        for rule in rules:
            rule_text = self.font_small.render(rule, True, (255, 255, 255))
            rule_rect = rule_text.get_rect(center=(self.screen_width // 2, y_offset))
            surface.blit(rule_text, rule_rect)
            y_offset += 35

    def draw_score(self, surface):
        """Draw the score display."""
        score_text = self.font_medium.render(
            f"You: {self.player_score}  |  AI: {self.ai_score}",
            True, (255, 255, 255)
        )
        score_rect = score_text.get_rect(center=(self.screen_width // 2, 30))
        surface.blit(score_text, score_rect)

        round_text = self.font_small.render(
            f"Round {self.current_round}",
            True, (255, 255, 255)
        )
        round_rect = round_text.get_rect(center=(self.screen_width // 2, 65))
        surface.blit(round_text, round_rect)

    def draw_game_over(self, surface):
        """Draw the game over screen."""
        title = self.font_large.render("GAME OVER", True, (255, 255, 255))
        title_rect = title.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 100))
        surface.blit(title, title_rect)

        winner = self.font_medium.render(self.winner_message, True, (255, 255, 0))
        winner_rect = winner.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
        surface.blit(winner, winner_rect)

        final_score = self.font_small.render(
            f"Final Score - You: {self.player_score}  AI: {self.ai_score}",
            True, (255, 255, 255)
        )
        final_score_rect = final_score.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 60))
        surface.blit(final_score, final_score_rect)

        restart = self.font_small.render("Click anywhere to play again", True, (255, 255, 255))
        restart_rect = restart.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 120))
        surface.blit(restart, restart_rect)
