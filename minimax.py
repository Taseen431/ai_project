from utils.math import manhattan_distance, get_neighbors
from config import MINIMAX_DEPTH, FIRE_RANGE, FIRE_DAMAGE
import copy

class MinimaxAI:
    """Minimax with Alpha-Beta Pruning for Ship A (Strategic Planner)"""
    
    def __init__(self, ship, enemy, board):
        self.ship = ship
        self.enemy = enemy
        self.board = board
    
    def get_best_action(self):
        """
        Get best action using Minimax with Alpha-Beta Pruning
        Returns: ('move', position) or ('fire', position) or ('wait', None)
        """
        best_score = float('-inf')
        best_action = ('wait', None)
        alpha = float('-inf')
        beta = float('inf')
        
        # Generate possible actions
        actions = self._generate_actions(self.ship, self.enemy)
        
        for action in actions:
            # Simulate action
            score = self._minimax(action, MINIMAX_DEPTH - 1, alpha, beta, False)
            
            if score > best_score:
                best_score = score
                best_action = action
                alpha = max(alpha, score)
        
        return best_action
    
    def _minimax(self, action, depth, alpha, beta, is_maximizing):
        """Minimax algorithm with alpha-beta pruning"""
        # Base case: depth limit or game over
        if depth == 0:
            return self._evaluate_state(action)
        
        if is_maximizing:
            # Maximizing player (our ship)
            max_eval = float('-inf')
            actions = self._generate_actions(self.ship, self.enemy)
            
            for action in actions[:5]:  # Limit branching factor
                eval_score = self._minimax(action, depth - 1, alpha, beta, False)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # Beta cutoff
            
            return max_eval
        else:
            # Minimizing player (enemy ship)
            min_eval = float('inf')
            actions = self._generate_actions(self.enemy, self.ship)
            
            for action in actions[:5]:  # Limit branching factor
                eval_score = self._minimax(action, depth - 1, alpha, beta, True)
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break  # Alpha cutoff
            
            return min_eval
    
    def _generate_actions(self, ship, opponent):
        """Generate possible actions for a ship"""
        actions = []
        
        # Movement actions
        for neighbor in get_neighbors(ship.position, self.board.size):
            if self.board.is_valid_position(neighbor) and neighbor != opponent.position:
                distance = manhattan_distance(ship.position, neighbor)
                if distance <= 2:  # Ship speed
                    actions.append(('move', neighbor))
        
        # Fire action
        if ship.ammo > 0 and ship.can_fire_at(opponent.position, self.board):
            actions.append(('fire', opponent.position))
        
        # Wait action
        actions.append(('wait', None))
        
        return actions
    
    def _evaluate_state(self, action):
        """
        Evaluate state after action using heuristic
        Higher score = better for our ship
        """
        score = 0
        action_type, target = action
        
        # Current state evaluation
        score += self.ship.health * 2  # Our health is valuable
        score -= self.enemy.health * 2  # Enemy health is bad for us
        score += self.ship.ammo * 10  # Ammo is valuable
        score += self.ship.score  # Current score matters
        
        # Distance to enemy (Manhattan)
        enemy_distance = manhattan_distance(self.ship.position, self.enemy.position)
        
        if action_type == 'move':
            # Evaluate move
            new_distance = manhattan_distance(target, self.enemy.position)
            
            # Prefer moves that maintain good distance
            if self.ship.health > 40 and self.ship.ammo > 2:
                # Aggressive: get closer for attack
                if new_distance <= FIRE_RANGE:
                    score += 30
                score -= new_distance * 2
            else:
                # Defensive: keep distance
                score += new_distance * 3
            
            # Penalize moves towards enemy if low health
            if self.ship.health < 40:
                if new_distance < enemy_distance:
                    score -= 50
            
            # Check for resources
            for res_pos, resource in self.board.resources.items():
                res_distance = manhattan_distance(target, res_pos)
                if resource['type'] == 'repair' and self.ship.health < 70:
                    score += max(0, 20 - res_distance * 2)
                elif resource['type'] == 'ammo' and self.ship.ammo < 3:
                    score += max(0, 15 - res_distance * 2)
        
        elif action_type == 'fire':
            # Firing is valuable
            score += 50
            # Potential damage to enemy
            score += FIRE_DAMAGE * 2
            # But costs ammo
            score -= 5
        
        elif action_type == 'wait':
            # Waiting is usually not great
            score -= 10
        
        # Survival bonus
        if self.ship.health > 0:
            score += 100
        
        return score


class SimpleMinimaxMove:
    """Simplified minimax decision for movement"""
    
    @staticmethod
    def get_best_move(ship, enemy, board, position_history=None):
        """Get best move position using simplified minimax"""
        if position_history is None:
            position_history = []
        
        best_score = float('-inf')
        best_pos = ship.position
        
        # Evaluate possible moves
        for neighbor in get_neighbors(ship.position, board.size):
            if board.is_valid_position(neighbor) and neighbor != enemy.position:
                distance = manhattan_distance(ship.position, neighbor)
                if distance <= 2:  # Within ship speed
                    score = SimpleMinimaxMove._evaluate_position(
                        neighbor, ship, enemy, board, position_history
                    )
                    if score > best_score:
                        best_score = score
                        best_pos = neighbor
        
        return best_pos
    
    @staticmethod
    def _evaluate_position(pos, ship, enemy, board, position_history=None):
        """Evaluate position quality"""
        if position_history is None:
            position_history = []
        
        score = 0
        
        # CRITICAL: Penalize recent positions to prevent oscillation
        if pos in position_history[-3:]:  # Last 3 positions
            score -= 100  # Heavy penalty
        
        enemy_dist = manhattan_distance(pos, enemy.position)
        current_dist = manhattan_distance(ship.position, enemy.position)
        
        # Strategic positioning based on health
        if ship.health > 40 and ship.ammo > 2:
            # Aggressive: stay in firing range
            if enemy_dist <= FIRE_RANGE:
                score += 40
            # Heavy bonus for moving horizontally/vertically toward enemy (not oscillating)
            dx = abs(pos[0] - enemy.position[0])
            dy = abs(pos[1] - enemy.position[1])
            if (dx == 0 or dy == 0) and enemy_dist < current_dist:  # Aligned and closer
                score += 40
            score -= enemy_dist
        else:
            # Defensive: keep safe distance
            score += enemy_dist * 2
            if enemy_dist < 3:
                score -= 30
        
        # Resource evaluation
        for res_pos, resource in board.resources.items():
            res_dist = manhattan_distance(pos, res_pos)
            if resource['type'] == 'repair' and ship.health < 70:
                score += max(0, 15 - res_dist)
            elif resource['type'] == 'ammo' and ship.ammo < 3:
                score += max(0, 10 - res_dist)
        
        # Tie-breaker: prefer positions that align horizontally or vertically with enemy
        if pos[0] == enemy.position[0] or pos[1] == enemy.position[1]:
            score += 5
        
        return score