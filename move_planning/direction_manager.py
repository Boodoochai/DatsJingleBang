"""
Класс для управления направлениями движения и их приоритетами.
"""

import random
from typing import List, Tuple, Optional
from ObstacleDistanceFinder import find_nearest_obstacle_distance, find_nearest_safe_distance
from ObstacleChecker import has_obstacle_nearby
from .game_state import GameState


class DirectionManager:
    """
    Класс для управления направлениями движения и их сортировкой по различным критериям.
    """
    
    # Ортогональные направления движения (только соседние клетки)
    # Убраны диагональные направления, чтобы избежать проблем с промежуточными клетками
    DIRECTIONS = [(1, 0), (0, 1), (-1, 0), (0, -1)]  # вправо, вверх, влево, вниз
    
    # Константы для сортировки
    DEFAULT_DISTANCE = 100000
    
    def __init__(self, game_state: GameState):
        """
        Инициализирует менеджер направлений с игровым состоянием.
        
        Args:
            game_state: Объект GameState с данными игры
        """
        self.game_state = game_state
    
    def get_safe_directions_sorted(self, pos: List[int], 
                                   game_state_dict: dict) -> List[Tuple[int, Tuple[int, int]]]:
        """
        Возвращает направления, отсортированные по безопасности (расстояние до безопасной зоны).
        
        Используется в EscapeStrategy для поиска безопасного пути.
        
        Args:
            pos: Текущая позиция [x, y]
            game_state_dict: Словарь с данными игры для передачи в find_nearest_safe_distance
        
        Returns:
            Список кортежей (расстояние, направление), отсортированный по возрастанию расстояния
        """
        nnapr = []
        random.shuffle(self.DIRECTIONS)
        for direction in self.DIRECTIONS:
            next_x = pos[0] + direction[0]
            next_y = pos[1] + direction[1]
            dist = find_nearest_safe_distance([next_x, next_y], game_state_dict)
            if dist is None:
                dist = self.DEFAULT_DISTANCE
            nnapr.append((dist, direction))
        
        nnapr.sort()
        return nnapr
    
    def get_obstacle_directions_sorted(self, pos: List[int], 
                                       obstacles: List[List[int]], 
                                       walls: List[List[int]], 
                                       bomb_cells: List[List[int]],
                                       game_state_dict: dict,
                                       excluded_obstacles: set = None) -> List[Tuple]:
        """
        Возвращает направления, отсортированные по приоритету для охоты на препятствия.
        
        Сортировка по:
        1. Наличие препятствия рядом (больше = лучше)
        2. Расстояние до препятствия (меньше = лучше, с минусом)
        3. Случайное значение для разнообразия
        
        Args:
            pos: Текущая позиция [x, y]
            obstacles: Список препятствий
            walls: Список стен
            bomb_cells: Список клеток с бомбами
            game_state_dict: Словарь с данными игры
            excluded_obstacles: Множество координат препятствий (x, y), которые нужно исключить из поиска
        
        Returns:
            Список кортежей (has_obstacle_nearby, -distance, random_value, direction, obstacle_point),
            отсортированный по убыванию приоритета
        """
        nnapr = []
        for direction in self.DIRECTIONS:
            next_x = pos[0] + direction[0]
            next_y = pos[1] + direction[1]
            distance, point = find_nearest_obstacle_distance(
                [next_x, next_y], game_state_dict, excluded_obstacles
            )
            if distance is None:
                distance = self.DEFAULT_DISTANCE
            
            # Для has_obstacle_nearby также нужно исключить препятствия
            # Фильтруем obstacles, исключая excluded_obstacles
            filtered_obstacles = obstacles
            if excluded_obstacles:
                excluded_set = set()
                for obs in excluded_obstacles:
                    if isinstance(obs, (list, tuple)) and len(obs) >= 2:
                        excluded_set.add((obs[0], obs[1]))
                    else:
                        excluded_set.add(obs)
                filtered_obstacles = [
                    obs for obs in obstacles 
                    if (obs[0], obs[1]) not in excluded_set
                ]
            
            has_obstacle = has_obstacle_nearby([next_x, next_y], filtered_obstacles, walls, bomb_cells)
            random_value = random.randint(0, 10)
            
            nnapr.append((has_obstacle, -distance, random_value, direction, point))
        
        nnapr.sort(reverse=True)
        return nnapr

