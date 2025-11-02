import heapq
from utils.math import manhattan_distance, euclidean_distance, get_neighbors
from config import GRID_SIZE

class BestFirstSearch:
    """Greedy Best-First Search with tactical scoring (for Ship B - Aggressive)"""
    
    @staticmethod
    def find_path(start, goal, board, other_ship_pos, max_steps=2):
        """
        Find path using Greedy Best-First Search with tactical considerations
        Returns list of positions (limited to max_steps moves)
        """
        if start == goal:
            return [start]
        
        def tactical_score(pos):
            """Calculate tactical score for aggressive behavior"""
            dist_to_goal = manhattan_distance(pos, goal)
            dist_to_enemy = manhattan_distance(pos, other_ship_pos)
            score = 0
            
            # Aggressive positioning
            if 2 <= dist_to_enemy <= 3:  # Optimal firing range
                score += 150
            elif dist_to_enemy <= 5:  # Close to firing range
                score += 80
            
            # Immediate attack opportunity
            if pos[0] == other_ship_pos[0] or pos[1] == other_ship_pos[1]:
                score += 50  # Bonus for lining up shots
                
            # Avoid bad positions
            if pos in board.mines:
                score -= 1000
            if dist_to_enemy <= 1:  # Too close
                score -= 800
                
            # Aggressive movement
            score -= dist_to_goal * 2  # Strong preference for moving toward goal
            
            return -score  # Negative because heapq is min-heap
        
        # Priority queue: (tactical_score, position, path)
        frontier = [(tactical_score(start), start, [start])]
        visited = set()
        
        while frontier:
            _, current, path = heapq.heappop(frontier)
            
            if current in visited:
                continue
            
            visited.add(current)
            
            # Check if reached goal
            if current == goal:
                return path[:max_steps + 1]
            
            # Don't expand beyond max_steps
            if len(path) > max_steps:
                continue
            
            # Explore neighbors aggressively
            for neighbor in get_neighbors(current, board.size):
                if neighbor not in visited and board.is_valid_position(neighbor):
                    # Can move through enemy position if it's the goal
                    if neighbor != other_ship_pos or neighbor == goal:
                        new_path = path + [neighbor]
                        score = tactical_score(neighbor)
                        heapq.heappush(frontier, (score, neighbor, new_path))
        
        # No path found, return start position
        return [start]
    
    @staticmethod
    def get_next_move(start, goal, board, other_ship_pos):
        """Get next move towards goal"""
        path = BestFirstSearch.find_path(start, goal, board, other_ship_pos)
        if len(path) > 1:
            return path[1]
        return start


class AStarSearch:
    """A* Search using Manhattan distance (primary pathfinding for Ship B, helper for Ship A)"""
    
    @staticmethod
    def find_path(start, goal, board, other_ship_pos, max_steps=2):
        """
        Find path using A* with Manhattan distance and combat positioning
        Returns list of positions
        """
        if start == goal:
            return [start]
            
        def position_score(pos):
            """Calculate position score considering combat and safety"""
            dist = manhattan_distance(pos, other_ship_pos)
            score = 0
            
            # Heavily penalize overlapping or adjacent positions
            if dist == 0:  # Overlapping
                score -= 2000
            elif dist == 1:  # Adjacent
                score -= 1000
                
            # Combat distance scoring
            if dist == 2:  # Optimal firing range
                score += 100
            elif dist == 3:  # Good firing range
                score += 80
            elif dist <= 5:  # Decent tactical distance
                score += 40
                
            # Safety scoring
            if pos in board.mines:  # Avoid mines completely
                score -= 2000
            # Check adjacent positions for mines
            for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
                check_pos = (pos[0] + dx, pos[1] + dy)
                if board.is_valid_position(check_pos) and check_pos in board.mines:
                    score -= 500  # Heavy penalty for being next to mines
                    
            return -score  # Negate score since heapq is min-heap
            
        # Priority queue: (f_score, g_score, position, path)
        frontier = []
        initial_h = manhattan_distance(start, goal)
        initial_pos_score = position_score(start)
        heapq.heappush(frontier, (initial_h + initial_pos_score, 0, start, [start]))
        visited = {}  # position -> best g_score
        
        while frontier:
            f_score, g_score, current, path = heapq.heappop(frontier)
            
            # Check if we found a better path to this position
            if current in visited and visited[current] <= g_score:
                continue
            
            visited[current] = g_score
            
            # Check if reached goal
            if current == goal:
                return path[:max_steps + 1]
            
            # Don't expand beyond reasonable depth
            if len(path) > max_steps:
                continue
            
            # Explore neighbors
            for neighbor in get_neighbors(current, board.size):
                if board.is_valid_position(neighbor):
                    # Can't move through other ship
                    if neighbor != other_ship_pos or neighbor == goal:
                        new_g = g_score + 1
                        new_h = manhattan_distance(neighbor, goal)
                        new_f = new_g + new_h
                        new_path = path + [neighbor]
                        
                        if neighbor not in visited or visited[neighbor] > new_g:
                            heapq.heappush(frontier, (new_f, new_g, neighbor, new_path))
        
        # No path found
        return [start]
    
    @staticmethod
    def get_next_move(start, goal, board, other_ship_pos):
        """Get next move towards goal using A*"""
        path = AStarSearch.find_path(start, goal, board, other_ship_pos)
        if len(path) > 1:
            return path[1]
        return start


def find_nearest_resource(ship_pos, resources, resource_type=None):
    """Find nearest resource of given type"""
    candidates = []
    
    for pos, resource in resources.items():
        if resource_type is None or resource['type'] == resource_type:
            distance = manhattan_distance(ship_pos, pos)
            candidates.append((distance, pos))
    
    if candidates:
        candidates.sort()
        return candidates[0][1]
    
    return None


def find_hiding_position(ship_pos, enemy_pos, islands, board_size):
    """Find safe hiding position behind island (no line of sight to enemy)"""
    from utils.math import is_line_of_sight_clear
    
    # Find positions near islands that block line of sight
    candidates = []
    
    for island_pos in islands:
        # Check positions around island
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                pos = (island_pos[0] + dx, island_pos[1] + dy)
                
                if (0 <= pos[0] < board_size and 
                    0 <= pos[1] < board_size and
                    pos not in islands):
                    
                    # Check if this position has no line of sight to enemy
                    if not is_line_of_sight_clear(pos, enemy_pos, islands):
                        distance = manhattan_distance(ship_pos, pos)
                        candidates.append((distance, pos))
    
    if candidates:
        candidates.sort()
        return candidates[0][1]
    
    # No hiding spot found, move away from enemy
    return None