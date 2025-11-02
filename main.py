import pygame
import sys
import random
from config import *
from game.board import Board
from game.ship import Ship
from game.world_renderer import WorldRenderer
from ai.controller import AIController
from ui.menu import MainMenu
from ui.scoreboard_ui import ScoreboardUI
from ui.game_over import GameOverScreen
from utils.assets import asset_manager
from utils.scoreboard import Scoreboard
from utils.random_seed import random_seed_manager
from utils.game_logger import game_logger

class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Pirate Ship Battle - Combat Focused")
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        asset_manager.load_assets()
        
        self.state = 'menu'
        
        self.menu = MainMenu(self.screen)
        self.scoreboard_ui = ScoreboardUI(self.screen)
        self.game_over_screen = GameOverScreen(self.screen)
        
        self.scoreboard = Scoreboard()
        
        self.board = None
        self.ship_a = None
        self.ship_b = None
        self.renderer = None
        self.ai_a = None
        self.ai_b = None
        
        self.winner = None
        self.game_over_reason = ""
        self.auto_play = True
        self.turn_delay = 350  # Faster for action
        self.last_turn_time = 0
    
    def new_game(self):
        """Initialize combat-focused game"""
        random_seed_manager.set_seed()
        game_logger.clear()
        
        self.board = Board()
        self.board.initialize()
        
        # Far apart starting positions for exploration
        # Ship A: top-left, Ship B: bottom-right
        self.ship_a = Ship("Ship A", (1, 1), 'red', 'strategic')
        self.ship_b = Ship("Ship B", (GRID_SIZE - 2, GRID_SIZE - 2), 'blue', 'aggressive')
        
        self.ai_a = AIController(self.ship_a, 'strategic')
        self.ai_b = AIController(self.ship_b, 'aggressive')
        
        self.renderer = WorldRenderer(self.screen)
        
        self.winner = None
        self.game_over_reason = ""
        self.state = 'game'
        
        game_logger.log_game_start(self.ship_a, self.ship_b)
        game_logger.log("Battle begins! Ships start far apart for strategic exploration.", 'info')
        
        asset_manager.play_music()
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if self.state == 'menu':
                action = self.menu.handle_event(event)
                if action == 'start':
                    self.new_game()
                elif action == 'scoreboard':
                    self.state = 'scoreboard'
                    self.scoreboard_ui.scoreboard.load()
                elif action == 'quit':
                    self.running = False
            
            elif self.state == 'scoreboard':
                action = self.scoreboard_ui.handle_event(event)
                if action == 'back':
                    self.state = 'menu'
            
            elif self.state == 'gameover':
                action = self.game_over_screen.handle_event(event, game_logger)
                if action == 'rematch':
                    self.new_game()
                elif action == 'menu':
                    self.state = 'menu'
                    asset_manager.stop_music()
            
            elif self.state == 'game':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.auto_play = not self.auto_play
                        game_logger.log("Game " + ("RESUMED" if self.auto_play else "PAUSED"), 'info')
                    elif event.key == pygame.K_ESCAPE:
                        self.state = 'menu'
                        asset_manager.stop_music()
                    elif event.key == pygame.K_UP:
                        self.turn_delay = max(100, self.turn_delay - 50)
                    elif event.key == pygame.K_DOWN:
                        self.turn_delay = min(1000, self.turn_delay + 50)
                    elif event.key == pygame.K_l:
                        self.renderer.show_log_panel = not self.renderer.show_log_panel
    
    def update(self):
        if self.state == 'game':
            self.update_game()
            if self.ship_a:
                self.ship_a.update_animation()
            if self.ship_b:
                self.ship_b.update_animation()
        
        if self.renderer:
            self.renderer.update_animations()
    
    def update_game(self):
        if not self.ship_a.is_alive or not self.ship_b.is_alive:
            self.end_game()
            return
        
        if self.board.turn > MAX_TURNS:
            self.end_game()
            return
        
        if self.auto_play:
            current_time = pygame.time.get_ticks()
            if current_time - self.last_turn_time > self.turn_delay:
                self.execute_turn()
                self.last_turn_time = current_time
    
    def execute_turn(self):
        game_logger.log_turn_start(self.board.turn)
        
        # Randomize turn order each turn for fairness
        # Both ships have equal chance to act first
        ships_alive = []
        if self.ship_a.is_alive:
            ships_alive.append(('a', self.ship_a, self.ship_b, self.ai_a))
        if self.ship_b.is_alive:
            ships_alive.append(('b', self.ship_b, self.ship_a, self.ai_b))
        
        # Randomize order
        random.shuffle(ships_alive)
        
        # Execute turns in random order
        for ship_id, ship, enemy, ai_controller in ships_alive:
            self.execute_ship_turn(ship, enemy, ai_controller)
        
        self.board.next_turn()
    
    def execute_ship_turn(self, ship, enemy, ai_controller):
        old_pos = ship.position
        
        action_type, target = ai_controller.decide_action(self.board, enemy)
        
        if action_type == 'move' and target:
            if ship.can_move_to(target, self.board, enemy):
                ship.move_to(target)
                if old_pos != target:
                    game_logger.log_movement(ship.name, old_pos, target)
                
                # Check for mine AFTER successful move
                if self.board.trigger_mine(target):
                    ship.take_damage(MINE_DAMAGE)
                    ship.add_score(POINTS_MINE_PENALTY)
                    self.renderer.add_explosion(target)
                    asset_manager.play_sound('mine')
                    game_logger.log_mine_hit(ship.name, MINE_DAMAGE)
                
                resource_type = self.board.collect_resource(target)
                if resource_type == 'ammo':
                    ship.add_ammo(AMMO_CRATE_BONUS)
                    ship.add_score(POINTS_AMMO_CRATE)
                    game_logger.log_resource_collected(ship.name, resource_type, AMMO_CRATE_BONUS)
                elif resource_type == 'repair':
                    ship.heal(REPAIR_KIT_BONUS)
                    ship.add_score(POINTS_REPAIR_KIT)
                    game_logger.log_resource_collected(ship.name, resource_type, REPAIR_KIT_BONUS)
        
        elif action_type == 'fire' and target:
            if ship.fire():
                self.renderer.add_projectile(ship.position, target)
                asset_manager.play_sound('cannon')
                
                damage = FIRE_DAMAGE
                is_critical = random.random() < CRITICAL_HIT_CHANCE
                
                if is_critical:
                    damage = int(damage * 1.5)
                
                game_logger.log_fire(ship.name, target, True, damage, is_critical)
                
                enemy.take_damage(damage)
                ship.add_score(POINTS_HIT_ENEMY)
                
                game_logger.log_damage(enemy.name, damage, ship.name)
                
                if not enemy.is_alive:
                    ship.add_score(POINTS_DESTROY_ENEMY)
                    game_logger.log_ship_destroyed(enemy.name)
    
    def end_game(self):
        if not self.ship_a.is_alive and not self.ship_b.is_alive:
            self.winner = "Draw"
            self.game_over_reason = "Both ships destroyed"
        elif not self.ship_a.is_alive:
            self.winner = "Ship B"
            self.game_over_reason = "Ship A destroyed"
        elif not self.ship_b.is_alive:
            self.winner = "Ship A"
            self.game_over_reason = "Ship B destroyed"
        else:
            final_a = self.ship_a.get_final_score()
            final_b = self.ship_b.get_final_score()
            
            if final_a > final_b:
                self.winner = "Ship A"
                self.game_over_reason = f"Higher score after {MAX_TURNS} turns ({final_a} vs {final_b})"
            elif final_b > final_a:
                self.winner = "Ship B"
                self.game_over_reason = f"Higher score after {MAX_TURNS} turns ({final_b} vs {final_a})"
            else:
                self.winner = "Draw"
                self.game_over_reason = f"Equal scores after {MAX_TURNS} turns ({final_a})"
        
        game_logger.log_game_end(self.winner, self.game_over_reason)
        
        # Export game log automatically when game ends
        game_logger.export_to_text()
        
        self.scoreboard.add_score(
            self.winner,
            self.ship_a.get_final_score(),
            self.ship_b.get_final_score(),
            self.board.turn
        )
        
        self.state = 'gameover'
    
    def draw(self):
        if self.renderer and self.renderer.background:
            self.screen.blit(self.renderer.background, (0, 0))
        else:
            self.screen.fill(BOARD_BG)
        
        if self.state == 'menu':
            self.menu.draw()
        
        elif self.state == 'scoreboard':
            self.scoreboard_ui.draw()
        
        elif self.state == 'game':
            self.draw_game()
        
        elif self.state == 'gameover':
            self.game_over_screen.draw(
                self.winner, self.ship_a, self.ship_b,
                self.board.turn, self.game_over_reason, game_logger
            )
        
        pygame.display.flip()
    
    def draw_game(self):
        # Draw log first (background)
        self.renderer.draw_log_panel(game_logger)
        
        # Draw game board
        self.renderer.draw_grid(self.board)
        self.renderer.draw_islands(self.board)
        self.renderer.draw_resources(self.board)
        
        if self.ship_a.is_alive:
            self.renderer.draw_ship(self.ship_a)
        if self.ship_b.is_alive:
            self.renderer.draw_ship(self.ship_b)
        
        self.renderer.draw_projectiles()
        self.renderer.draw_explosions()
        
        self.renderer.draw_hud(self.ship_a, self.ship_b, self.board.turn)
        
        # DEBUG INFO: Show firing conditions
        if self.ship_a and self.ship_b:
            from utils.math import manhattan_distance, is_line_of_sight_clear
            pos_a = self.ship_a.position
            pos_b = self.ship_b.position
            
            same_row = (pos_a[1] == pos_b[1])
            same_col = (pos_a[0] == pos_b[0])
            distance = manhattan_distance(pos_a, pos_b)
            los = is_line_of_sight_clear(pos_a, pos_b, self.board.islands)
            
            can_a_fire = self.ship_a.can_fire_at(pos_b, self.board)
            can_b_fire = self.ship_b.can_fire_at(pos_a, self.board)
            
            debug_lines = [
                f"DEBUG: A{pos_a} B{pos_b} | Distance: {distance} | FIRE_RANGE: {FIRE_RANGE}",
                f"Same Row: {same_row} | Same Col: {same_col} | LOS: {los} | Can Fire: A={can_a_fire} B={can_b_fire}",
                f"A Ammo: {self.ship_a.ammo} | B Ammo: {self.ship_b.ammo}"
            ]
            
            y_offset = 10
            for line in debug_lines:
                txt = self.renderer.small_font.render(line, True, CYAN)
                bg = pygame.Rect(10, y_offset, txt.get_width() + 10, 16)
                pygame.draw.rect(self.screen, BLACK, bg, border_radius=2)
                pygame.draw.rect(self.screen, CYAN, bg, 1, border_radius=2)
                self.screen.blit(txt, (15, y_offset + 2))
                y_offset += 18
        
        # Controls
        instructions = [
            f"SPACE: {'▶' if self.auto_play else '⏸'} | ESC: Menu | ↑↓: Speed({self.turn_delay}ms) | L: Log",
        ]
        
        for i, text in enumerate(instructions):
            inst = self.renderer.small_font.render(text, True, WHITE)
            bg = pygame.Rect(8, SCREEN_HEIGHT - 30 + i * 20, inst.get_width() + 8, 18)
            pygame.draw.rect(self.screen, BLACK, bg, border_radius=4)
            pygame.draw.rect(self.screen, CYAN, bg, 1, border_radius=4)
            self.screen.blit(inst, (12, SCREEN_HEIGHT - 28 + i * 20))


if __name__ == "__main__":
    game = Game()
    game.run()