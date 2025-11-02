import pygame
from config import *
from ui.menu import Button

class GameOverScreen:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 72)
        self.button_font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.log_font = pygame.font.Font(None, 16)
        
        # Buttons
        button_width = 280
        button_height = 65
        center_x = SCREEN_WIDTH // 2 - button_width // 2
        
        self.rematch_button = Button(
            center_x, 500, button_width, button_height,
            "Rematch", GREEN
        )
        
        self.menu_button = Button(
            center_x, 580, button_width, button_height,
            "Main Menu", BLUE
        )

        self.view_log_button = Button(
            center_x, 660, button_width, button_height,
            "View Full Log", ORANGE
        )
        
        self.viewing_log = False
        self.log_scroll_offset = 0
    
    def draw(self, winner, ship_a, ship_b, turns, reason, game_logger=None):
        if self.viewing_log and game_logger:
            self._draw_log_view(game_logger)
        else:
            self._draw_results(winner, ship_a, ship_b, turns, reason)
    
    def _draw_results(self, winner, ship_a, ship_b, turns, reason):
        """Draw game results"""
        self.screen.fill(DARK_GRAY)
        
        # Winner announcement
        if winner == "Draw":
            title = self.font.render("DRAW", True, YELLOW)
            winner_color = YELLOW
        elif winner == "Ship A":
            title = self.font.render("SHIP A WINS!", True, RED)
            winner_color = RED
        else:
            title = self.font.render("SHIP B WINS!", True, BLUE)
            winner_color = BLUE
        
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)
        
        # Reason
        reason_text = self.small_font.render(reason, True, LIGHT_GRAY)
        reason_rect = reason_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(reason_text, reason_rect)
        
        # Stats boxes
        box_width = 350
        box_height = 280
        box_y = 200
        
        # Ship A box
        ship_a_box = pygame.Rect(SCREEN_WIDTH // 2 - box_width - 30, box_y, box_width, box_height)
        pygame.draw.rect(self.screen, (40, 40, 40), ship_a_box, border_radius=15)
        pygame.draw.rect(self.screen, RED, ship_a_box, 3, border_radius=15)
        
        # Ship B box
        ship_b_box = pygame.Rect(SCREEN_WIDTH // 2 + 30, box_y, box_width, box_height)
        pygame.draw.rect(self.screen, (40, 40, 40), ship_b_box, border_radius=15)
        pygame.draw.rect(self.screen, BLUE, ship_b_box, 3, border_radius=15)
        
        # Ship A stats
        self._draw_ship_final_stats(ship_a, SCREEN_WIDTH // 2 - box_width - 10, box_y + 20, RED)
        
        # Ship B stats
        self._draw_ship_final_stats(ship_b, SCREEN_WIDTH // 2 + 50, box_y + 20, BLUE)
        
        # Battle duration
        turns_bg = pygame.Rect(SCREEN_WIDTH // 2 - 150, 490, 300, 40)
        pygame.draw.rect(self.screen, (30, 30, 30), turns_bg, border_radius=8)
        pygame.draw.rect(self.screen, CYAN, turns_bg, 2, border_radius=8)
        
        turns_text = self.small_font.render(f"Battle Duration: {turns} turns", True, CYAN)
        turns_rect = turns_text.get_rect(center=(SCREEN_WIDTH // 2, 510))
        self.screen.blit(turns_text, turns_rect)
        
        # Buttons
        self.rematch_button.draw(self.screen, self.button_font)
        self.menu_button.draw(self.screen, self.button_font)
        self.view_log_button.draw(self.screen, self.button_font)

        # Footer
        footer = self.log_font.render("Press any button to continue", True, LIGHT_GRAY)
        footer_rect = footer.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        self.screen.blit(footer, footer_rect)
    
    def _draw_ship_final_stats(self, ship, x, y, color):
        """Draw final stats for one ship"""
        title = self.button_font.render(f"{ship.name.upper()}", True, color)
        self.screen.blit(title, (x, y))
        
        subtitle = self.small_font.render(
            "Strategic Planner" if ship.ai_type == 'strategic' else "Aggressive Fighter",
            True, LIGHT_GRAY
        )
        self.screen.blit(subtitle, (x, y + 40))
        
        stats_y = y + 80
        
        stats = [
            ("Final Health", f"{ship.health} HP"),
            ("Remaining Ammo", f"{ship.ammo}"),
            ("Battle Score", f"{ship.score}"),
            ("Health Bonus", f"+{ship.health // 2}"),
            ("FINAL SCORE", f"{ship.get_final_score()}", True)
        ]
        
        for i, stat in enumerate(stats):
            label = stat[0]
            value = stat[1]
            is_final = len(stat) > 2 and stat[2]
            
            if is_final:
                # Draw separator
                pygame.draw.line(self.screen, color, (x, stats_y - 10), (x + 300, stats_y - 10), 2)
                label_text = self.small_font.render(label, True, YELLOW)
                value_text = self.button_font.render(value, True, YELLOW)
            else:
                label_text = self.small_font.render(label, True, LIGHT_GRAY)
                value_text = self.small_font.render(value, True, WHITE)
            
            self.screen.blit(label_text, (x, stats_y))
            value_rect = value_text.get_rect(right=x + 310)
            value_rect.y = stats_y - (5 if is_final else 0)
            self.screen.blit(value_text, value_rect)
            
            stats_y += 40 if is_final else 32
    
    def _draw_log_view(self, game_logger):
        """Draw full game log view"""
        self.screen.fill(DARK_GRAY)
        
        # Title
        title = self.button_font.render("FULL BATTLE LOG", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 40))
        self.screen.blit(title, title_rect)
        
        # Log panel
        log_panel = pygame.Rect(50, 90, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 180)
        pygame.draw.rect(self.screen, (30, 30, 30), log_panel, border_radius=10)
        pygame.draw.rect(self.screen, CYAN, log_panel, 2, border_radius=10)
        
        # Get all logs
        all_logs = game_logger.get_all_logs()
        
        # Draw logs with scroll
        log_y = 110
        visible_logs = all_logs[self.log_scroll_offset:]
        
        for entry in visible_logs:
            if log_y > SCREEN_HEIGHT - 110:
                break
            
            # Color based on type
            colors = {
                'info': LOG_TEXT,
                'combat': ORANGE,
                'movement': CYAN,
                'resource': GREEN,
                'damage': RED,
                'mode': YELLOW,
                'critical': RED
            }
            color = colors.get(entry['type'], LOG_TEXT)
            
            # Format log
            log_text = game_logger.get_formatted_log(entry)
            
            text_surf = self.log_font.render(log_text, True, color)
            self.screen.blit(text_surf, (70, log_y))
            log_y += 18
        
        # Scroll instructions
        inst_box = pygame.Rect(SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT - 70, 400, 50)
        pygame.draw.rect(self.screen, (40, 40, 40), inst_box, border_radius=8)
        pygame.draw.rect(self.screen, CYAN, inst_box, 2, border_radius=8)
        
        inst_text = self.small_font.render("↑↓ Scroll | ESC: Back | E: Export", True, WHITE)
        inst_rect = inst_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 45))
        self.screen.blit(inst_text, inst_rect)
    
    def handle_event(self, event, game_logger=None):
        if self.viewing_log:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.viewing_log = False
                    self.log_scroll_offset = 0
                    return None
                elif event.key == pygame.K_UP:
                    self.log_scroll_offset = max(0, self.log_scroll_offset - 5)
                elif event.key == pygame.K_DOWN:
                    if game_logger:
                        max_offset = max(0, len(game_logger.get_all_logs()) - 30)
                        self.log_scroll_offset = min(max_offset, self.log_scroll_offset + 5)
                elif event.key == pygame.K_e:
                    if game_logger:
                        if game_logger.export_to_text():
                            print("Log exported to data/game_log.txt")
                return None

        if self.rematch_button.handle_event(event):
            return 'rematch'
        elif self.menu_button.handle_event(event):
            return 'menu'
        elif self.view_log_button.handle_event(event):
            self.viewing_log = True
            return None
        
        return None