"""Модуль для поиска расстояния до ближайшего препятствия с помощью BFS"""

from collections import deque
from typing import Optional, List, Tuple, Dict, Any


def find_nearest_obstacle_distance(cell: List[int], game_data: Dict[str, Any], 
                                    excluded_obstacles: set = None):
    """
    Находит расстояние от заданной клетки до ближайшего препятствия (obstacle)
    используя алгоритм поиска в ширину (BFS).
    
    BFS проходит только по соседним клеткам (4 направления: вверх, вниз, влево, вправо)
    и не может заходить в стены (walls).
    
    Args:
        cell: Координаты клетки [x, y] от которой ищется расстояние
        game_data: Словарь с данными игры, содержащий:
            - map_size: [width, height] - размер карты
            - arena: словарь с:
                - walls: список координат неразрушаемых стен [[x1, y1], [x2, y2], ...]
                - obstacles: список координат разрушаемых препятствий [[x1, y1], [x2, y2], ...]
        excluded_obstacles: Множество координат препятствий (x, y), которые нужно исключить из поиска.
                          Используется для координации целей между бомберами.
    
    Returns:
        tuple: (distance, obstacle_point) где:
            - distance: Расстояние до ближайшего препятствия (количество шагов) или 100000 если не найдено
            - obstacle_point: Координаты найденного препятствия [x, y] или [-1, -1] если не найдено
    """
    x, y = cell[0], cell[1]
    map_size = game_data["map_size"]
    width, height = map_size[0], map_size[1]
    arena = game_data["arena"]
    
    # Инициализируем множество исключенных препятствий
    if excluded_obstacles is None:
        excluded_obstacles = set()
    else:
        # Преобразуем список координат в множество кортежей, если нужно
        excluded_set = set()
        for obs in excluded_obstacles:
            if isinstance(obs, (list, tuple)) and len(obs) >= 2:
                excluded_set.add((obs[0], obs[1]))
            else:
                excluded_set.add(obs)
        excluded_obstacles = excluded_set
    
    # Получаем стены и препятствия
    walls = set()
    if "walls" in arena:
        for wall in arena["walls"]:
            walls.add((wall[0], wall[1]))
    
    obstacles = set()
    if "obstacles" in arena:
        for obstacle in arena["obstacles"]:
            obstacles.add((obstacle[0], obstacle[1]))
    
    # Исключаем препятствия из списка целей
    obstacles = obstacles - excluded_obstacles
    
    # Если препятствий нет (или все исключены), возвращаем None
    if not obstacles:
        return None, [-1, -1]
    
    # Если начальная клетка сама является препятствием (и не исключена), возвращаем 0
    if (x, y) in obstacles:
        return 0, [x, y]
    
    # Если начальная клетка является стеной, возвращаем None
    if (x, y) in walls:
        return None, [-1, -1]
    
    # Инициализация BFS
    queue = deque([(x, y, 0)])
    visited = {(x, y)}
    
    # Направления движения: вверх, вниз, влево, вправо
    directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
    
    # BFS поиск
    while queue:
        current_x, current_y, distance = queue.popleft()
        
        # Проверяем все соседние клетки
        for dx, dy in directions:
            next_x = current_x + dx
            next_y = current_y + dy
            
            # Проверяем границы карты
            if next_x < 0 or next_x >= width or next_y < 0 or next_y >= height:
                continue
            
            # Пропускаем уже посещенные клетки
            if (next_x, next_y) in visited:
                continue
            
            # Не заходим в стены
            if (next_x, next_y) in walls:
                continue
            
            # Если нашли препятствие (и оно не исключено), возвращаем расстояние + 1
            if (next_x, next_y) in obstacles:
                return distance + 1, [next_x, next_y]
            
            # Добавляем клетку в очередь для дальнейшего поиска
            visited.add((next_x, next_y))
            queue.append((next_x, next_y, distance + 1))
    
    # Если препятствие не найдено (недостижимо из-за стен или все исключены)
    return 100000, [-1, -1]

def is_cell_very_scary(x, y, bombs):
    for i in bombs:
        if (x == i['pos'][0] or y == i['pos'][1]) and abs(x - i['pos'][0]) + abs(y - i['pos'][1]) <= i['range']:
            return True
    return False

def find_nearest_safe_distance(cell: List[int], game_data: Dict[str, Any]) -> Optional[int]:
    """
    Находит расстояние от заданной клетки до ближайшего препятствия (obstacle)
    используя алгоритм поиска в ширину (BFS).

    BFS проходит только по соседним клеткам (4 направления: вверх, вниз, влево, вправо)
    и не может заходить в стены (walls).

    Args:
        cell: Координаты клетки [x, y] от которой ищется расстояние
        game_data: Словарь с данными игры, содержащий:
            - map_size: [width, height] - размер карты
            - arena: словарь с:
                - walls: список координат неразрушаемых стен [[x1, y1], [x2, y2], ...]
                - obstacles: список координат разрушаемых препятствий [[x1, y1], [x2, y2], ...]

    Returns:
        int: Расстояние до ближайшего препятствия (количество шагов)
        None: Если препятствие не найдено
    """
    x, y = cell[0], cell[1]
    map_size = game_data["map_size"]
    width, height = map_size[0], map_size[1]
    arena = game_data["arena"]

    # Получаем стены и препятствия
    walls = set()
    if "walls" in arena:
        for wall in arena["walls"]:
            walls.add((wall[0], wall[1]))
    if "obstacles" in arena:
        for wall in arena["obstacles"]:
            walls.add((wall[0], wall[1]))
    if "bombs" in arena:
        for wall in arena["bombs"]:
            walls.add((wall['pos'][0], wall['pos'][1]))

    # obstacles = set()
    # if "obstacles" in arena:
    #     for obstacle in arena["obstacles"]:
    #         obstacles.add((obstacle[0], obstacle[1]))
    #
    # # Если препятствий нет, возвращаем None
    # if not obstacles:
    #     return None


    # Если начальная клетка является стеной, возвращаем None
    if (x, y) in walls:
        return None

    # Если начальная клетка сама является препятствием, возвращаем 0
    if not is_cell_very_scary(x, y, arena.get('bombs', [])):
        return 0


    # Инициализация BFS
    queue = deque([(x, y, 0)])
    visited = {(x, y)}

    # Направления движения: вверх, вниз, влево, вправо
    directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]

    # BFS поиск
    while queue:
        current_x, current_y, distance = queue.popleft()

        # Проверяем все соседние клетки
        for dx, dy in directions:
            next_x = current_x + dx
            next_y = current_y + dy

            # Проверяем границы карты
            if next_x < 0 or next_x >= width or next_y < 0 or next_y >= height:
                continue

            # Пропускаем уже посещенные клетки
            if (next_x, next_y) in visited:
                continue

            # Не заходим в стены
            if (next_x, next_y) in walls:
                continue

            # Если нашли препятствие, возвращаем расстояние + 1
            if not is_cell_very_scary(next_x, next_y, arena.get('bombs', [])):
                return distance + 1

            # Добавляем клетку в очередь для дальнейшего поиска
            visited.add((next_x, next_y))
            queue.append((next_x, next_y, distance + 1))

    # Если препятствие не найдено (недостижимо из-за стен)
    return 100000
