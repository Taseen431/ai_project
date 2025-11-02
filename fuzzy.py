from config import *
from utils.math import manhattan_distance

class FuzzyLogic:
    """Fuzzy logic system for strategic decision making"""
    
    @staticmethod
    def triangular_membership(x, a, b, c):
        """Triangular membership function"""
        if x <= a or x >= c:
            return 0.0
        elif a < x <= b:
            return (x - a) / (b - a) if b != a else 1.0
        else:  # b < x < c
            return (c - x) / (c - b) if c != b else 1.0
    
    @staticmethod
    def trapezoidal_membership(x, a, b, c, d):
        """Trapezoidal membership function"""
        if x <= a or x >= d:
            return 0.0
        elif a < x <= b:
            return (x - a) / (b - a) if b != a else 1.0
        elif b < x <= c:
            return 1.0
        else:  # c < x < d
            return (d - x) / (d - c) if d != c else 1.0
    
    @staticmethod
    def get_health_membership(health):
        """Get fuzzy membership for health levels"""
        return {
            'low': FuzzyLogic.trapezoidal_membership(health, 0, 0, 20, 30),
            'medium': FuzzyLogic.triangular_membership(health, 20, 40, 60),
            'high': FuzzyLogic.trapezoidal_membership(health, 50, 70, 100, 100)
        }
    
    @staticmethod
    def get_ammo_membership(ammo):
        """Get fuzzy membership for ammo levels"""
        return {
            'empty': FuzzyLogic.trapezoidal_membership(ammo, 0, 0, 1, 2),
            'low': FuzzyLogic.triangular_membership(ammo, 1, 2, 4),
            'sufficient': FuzzyLogic.trapezoidal_membership(ammo, 3, 5, 20, 20)
        }
    
    @staticmethod
    def get_distance_membership(distance):
        """Get fuzzy membership for distance"""
        return {
            'near': FuzzyLogic.trapezoidal_membership(distance, 0, 0, 3, 4),  # Increased range for near
            'medium': FuzzyLogic.triangular_membership(distance, 3, 4, 6),    # Adjusted medium range
            'far': FuzzyLogic.trapezoidal_membership(distance, 5, 7, 100, 100)  # Reduced far threshold
        }
    
    @staticmethod
    def evaluate_mode(ship, environment):
        """
        Evaluate strategic mode using fuzzy rules
        Returns: ('attack', 'retreat', 'heal', 'reload', 'hide', 'explore')
        """
        health = ship.health
        ammo = ship.ammo
        
        health_fuzzy = FuzzyLogic.get_health_membership(health)
        ammo_fuzzy = FuzzyLogic.get_ammo_membership(ammo)
        
        enemy_visible = environment.get('enemy_visible', False)
        enemy_position = environment.get('enemy_position')
        resources = environment.get('resources', {})
        
        # Calculate distance to enemy if visible
        enemy_distance = 999
        if enemy_visible and enemy_position:
            enemy_distance = manhattan_distance(ship.position, enemy_position)
        
        distance_fuzzy = FuzzyLogic.get_distance_membership(enemy_distance)
        
        # Check for resources
        repair_kit_visible = any(r['type'] == 'repair' for r in resources.values())
        ammo_crate_visible = any(r['type'] == 'ammo' for r in resources.values())
        
        # FUZZY RULES
        modes = {}
        
        # Rule 1: HIDE/HEAL mode - Enhanced survival priority
        # More aggressive health thresholds for survival
        if health < 50:  # More conservative health threshold
            if repair_kit_visible and enemy_distance > 4:  # Only heal if enemy is far
                modes['heal'] = 1.0
                return 'heal'
            else:
                # Always prioritize hiding when health is critical
                if health < 30:
                    modes['hide'] = 1.0
                    return 'hide'
                # Consider hiding based on enemy presence and distance
                elif enemy_visible and enemy_distance <= 4:
                    modes['hide'] = 1.0
                    return 'hide'
        
        # Rule 2: ATTACK mode - More aggressive
        if enemy_visible and ammo > 0:
            # Scale attack strength with more emphasis on aggressive behavior
            health_factor = (health + 20) / SHIP_STARTING_HEALTH  # Add offset to maintain aggression at lower health
            attack_strength = max(
                distance_fuzzy['near'] * 2.0,      # Increased weight for close combat
                distance_fuzzy['medium'] * 1.5,    # Increased medium range aggression
                distance_fuzzy['far'] * 1.0        # Increased long range engagement
            ) * (ammo_fuzzy['sufficient'] + ammo_fuzzy['low'] * 0.5)  # More willing to use low ammo
            
            # Less reduction in attack tendency when damaged
            attack_strength *= (health_factor * 1.2)  # 20% boost to aggression
            
            if attack_strength > 0.2:  # Lower threshold to encourage attacks
                modes['attack'] = attack_strength * 1.5  # 50% boost to attack priority
        
        # Rule 3: RETREAT/HEAL mode - Only in critical situations
        if health < 40:  # Only retreat at lower health
            # Heal only if repair kit is very close and not in immediate combat
            if repair_kit_visible:
                heal_strength = (1.0 - health_fuzzy['high']) * (1.0 - distance_fuzzy['near'])
                if heal_strength > 0.6 and enemy_distance > 4:  # Stricter healing conditions
                    modes['heal'] = heal_strength
            else:
                # Retreat only in critical condition and enemy is close
                retreat_strength = (1.0 - health_fuzzy['high']) * distance_fuzzy['near']
                if health < 25 and retreat_strength > 0.7:  # Very strict retreat conditions
                    modes['retreat'] = retreat_strength
        
        # Rule 5: RELOAD mode - Quick reloading when needed
        # Get ammo if very low or if ammo crate is very close
        if ammo_crate_visible and (ammo < 2 or distance_fuzzy['near'] > 0.8):
            reload_strength = ammo_fuzzy['empty'] * (1.0 - distance_fuzzy['near'])
            # Allow reloading even in combat if ammo is critical
            if ammo == 0 or reload_strength > 0.7:
                modes['reload'] = reload_strength
        
        # Rule 6: EXPLORE mode - Aggressive exploration
        # Higher base value to encourage movement when no other priorities
        if not enemy_visible:
            modes['explore'] = 0.6  # Increased explore priority when enemy not visible
        else:
            modes['explore'] = 0.2  # Lower priority when enemy is visible
        
        # Select mode with highest membership
        if modes:
            best_mode = max(modes.items(), key=lambda x: x[1])
            return best_mode[0]
        
        return 'explore'
    
    @staticmethod
    def get_mode_priority(mode):
        """Get priority for mode (higher = more important)"""
        priorities = {
            'attack': 100,      # MAIN GOAL - Attack enemy (highest priority)
            'hide': 40,         # SURVIVAL - Only at critical health
            'heal': 60,         # Emergency healing when critical
            'reload': 50,       # Emergency reload when out of ammo
            'retreat': 40,      # Last resort defense
            'explore': 30       # Default - More aggressive exploration
        }
        return priorities.get(mode, 0)