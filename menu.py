import pygame
from config import *
from utils.assets import asset_manager

class Button:
    def __init__(self, x, y, width, height, text, color=BLUE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover = False
    
    def draw(self, screen, font):
        color = CYAN if self.hover else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=8)
        
        text_surf = font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.hover:
                asset_manager.play_sound('button')
                return True
        return False


class MainMenu:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 56)
        self.button_font = pygame.font.Font(None, 40)
        self.small_font = pygame.font.Font(None, 26)
        
        # Buttons
        button_width = 350
        button_height = 70
        center_x = SCREEN_WIDTH // 2 - button_width // 2
        start_y = 350
        
        self.start_button = Button(
            center_x, start_y, button_width, button_height,
            "Start Battle", BLUE
        )
        
        self.scoreboard_button = Button(
            center_x, start_y + 90, button_width, button_height,
            "Scoreboard", GREEN
        )
        
        self.quit_button = Button(
            center_x, start_y + 180, button_width, button_height,
            "Quit", RED
        )
    
    def draw(self):
        self.screen.fill(DARK_GRAY)
        
        # Title with shadow
        title = self.font.render("PIRATE SHIP BATTLE", True, BLACK)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2 + 3, 103))
        self.screen.blit(title, title_rect)
        
        title = self.font.render("PIRATE SHIP BATTLE", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        # Subtitle
        subtitle = self.small_font.render("AI vs AI Strategy Game", True, CYAN)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 160))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Info box
        info_box = pygame.Rect(SCREEN_WIDTH // 2 - 350, 200, 700, 120)
        pygame.draw.rect(self.screen, (40, 40, 40), info_box, border_radius=10)
        pygame.draw.rect(self.screen, CYAN, info_box, 2, border_radius=10)
        
        info_lines = [
            "Ship A: Strategic Planner (Minimax + Manhattan)",
            "Ship B: Aggressive Fighter (Best-First + Manhattan)",
            "Both use Fuzzy Logic for decision making",
            f"Battle Duration: {MAX_TURNS} turns | Islands: {MIN_ISLANDS}-{MAX_ISLANDS}"
        ]
        
        for i, line in enumerate(info_lines):
            text = self.small_font.render(line, True, LIGHT_GRAY)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 220 + i * 28))
            self.screen.blit(text, text_rect)
        
        # Buttons
        self.start_button.draw(self.screen, self.button_font)
        self.scoreboard_button.draw(self.screen, self.button_font)
        self.quit_button.draw(self.screen, self.button_font)
        
        # Footer
        footer = self.small_font.render("Watch AI ships battle autonomously!", True, LIGHT_GRAY)
        footer_rect = footer.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        self.screen.blit(footer, footer_rect)
    
    def handle_event(self, event):
        if self.start_button.handle_event(event):
            return 'start'
        elif self.scoreboard_button.handle_event(event):
            return 'scoreboard'
        elif self.quit_button.handle_event(event):
            return 'quit'
        return None