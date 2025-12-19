def has_obstacle_nearby(pos, obstacles):
    """
    Проверяет, есть ли препятствие рядом с позицией (слева, справа, сверху, снизу).
    
    Args:
        pos: [x, y] - позиция бомбера
        obstacles: список препятствий в формате [[x1, y1], [x2, y2], ...]
    
    Returns:
        bool: True если рядом есть препятствие, False иначе
    """
    x, y = pos[0], pos[1]
    
    # Проверяем все 4 направления: слева, справа, сверху, снизу
    nearby_positions = [
        [x - 1, y],  # Слева
        [x + 1, y],  # Справа
        [x, y - 1],  # Сверху
        [x, y + 1]   # Снизу
    ]
    
    # Проверяем, есть ли хотя бы одно препятствие в соседних клетках
    for nearby_pos in nearby_positions:
        if nearby_pos in obstacles:
            return True
    
    return False

