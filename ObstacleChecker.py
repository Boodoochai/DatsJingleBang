from ActivateBooster import radius228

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
    nearby_positions = []
    for i in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
        for j in range(1, radius228 + 1):
            nearby_positions.append([x + i[0] * radius228, y + i[1] * radius228])
    
    # Проверяем, есть ли хотя бы одно препятствие в соседних клетках
    for nearby_pos in nearby_positions:
        if nearby_pos in obstacles:
            return True
    
    return False

