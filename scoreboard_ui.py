import pygame
from config import *
from ui.menu import Button
from utils.scoreboard import Scoreboard

class ScoreboardUI:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 56)
        self.button_font = pygame.font.Font(None, 40)
        self.small_font = pygame.font.Font(None, 22)
        
        self.scoreboard = Scoreboard()
        
        # Back button
        self.back_button = Button(
            SCREEN_WIDTH // 2 - 125, SCREEN_HEIGHT - 90,
            250, 60, "Back to Menu", BLUE
        )
    
    def draw(self):
        self.screen.fill(DARK_GRAY)
        
        # Title
        title = self.font.render("SCOREBOARD", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 60))
        self.screen.blit(title, title_rect)
        
        # Statistics box
        stats = self.scoreboard.get_statistics()
        
        stats_box = pygame.Rect(SCREEN_WIDTH // 2 - 300, 130, 600, 140)
        pygame.draw.rect(self.screen, (40, 40, 40), stats_box, border_radius=10)
        pygame.draw.rect(self.screen, CYAN, stats_box, 3, border_radius=10)
        
        stats_y = 150
        stats_lines = [
            f"Total Games: {stats['total_games']}",
            f"Ship A Wins: {stats['ship_a_wins']} ({self._get_percentage(stats['ship_a_wins'], stats['total_games'])}%)",
            f"Ship B Wins: {stats['ship_b_wins']} ({self._get_percentage(stats['ship_b_wins'], stats['total_games'])}%)",
            f"Draws: {stats['draws']} ({self._get_percentage(stats['draws'], stats['total_games'])}%)"
        ]
        
        for line in stats_lines:
            text = self.small_font.render(line, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, stats_y))
            self.screen.blit(text, text_rect)
            stats_y += 32
        
        # Recent games
        recent_y = 300
        recent_title = self.button_font.render("Recent Battles", True, CYAN)
        recent_rect = recent_title.get_rect(center=(SCREEN_WIDTH // 2, recent_y))
        self.screen.blit(recent_title, recent_rect)
        
        # Games table
        table_box = pygame.Rect(100, recent_y + 50, SCREEN_WIDTH - 200, 450)
        pygame.draw.rect(self.screen, (30, 30, 30), table_box, border_radius=10)
        pygame.draw.rect(self.screen, CYAN, table_box, 2, border_radius=10)
        
        # Header
        header_y = recent_y + 70
        header_text = self.small_font.render(
            "Winner               Ship A       Ship B       Turns      Date",
            True, YELLOW
        )
        self.screen.blit(header_text, (130, header_y))
        
        # Separator line
        pygame.draw.line(self.screen, CYAN, (120, header_y + 30), (SCREEN_WIDTH - 120, header_y + 30), 1)
        
        recent_games = self.scoreboard.get_recent_scores(10)
        
        # Games
        game_y = header_y + 45
        for i, game in enumerate(recent_games):
            if game_y > SCREEN_HEIGHT - 150:
                break
            
            # Alternate row colors
            if i % 2 == 0:
                row_rect = pygame.Rect(110, game_y - 5, SCREEN_WIDTH - 220, 28)
                pygame.draw.rect(self.screen, (45, 45, 45), row_rect)
            
            # Winner color
            winner_color = RED if game['winner'] == 'Ship A' else (BLUE if game['winner'] == 'Ship B' else GRAY)
            
            winner_text = f"{game['winner']:<20}"
            scores_text = f"{game['ship_a_score']:<12} {game['ship_b_score']:<12} {game['turns']:<10}"
            date_text = game['date'].split()[0]  # Just date, no time
            
            text = self.small_font.render(winner_text, True, winner_color)
            self.screen.blit(text, (130, game_y))
            
            text = self.small_font.render(scores_text, True, WHITE)
            self.screen.blit(text, (280, game_y))
            
            text = self.small_font.render(date_text, True, LIGHT_GRAY)
            self.screen.blit(text, (550, game_y))
            
            game_y += 30
        
        # Back button
        self.back_button.draw(self.screen, self.button_font)
    
    def _get_percentage(self, wins, total):
        """Calculate win percentage"""
        if total == 0:
            return 0
        return round((wins / total) * 100, 1)
    
    def handle_event(self, event):
        if self.back_button.handle_event(event):
            return 'back'
        return None