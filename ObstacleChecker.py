from ActivateBooster import radius228

def has_obstacle_nearby(pos, obstacles, walls, bomb_cells):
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
    c = 0
    for i in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
        for j in range(1, radius228 + 1):
            p = [x + i[0] * j, y + i[1] * j]
            if p in obstacles:
                c += 1
                break
            elif p in walls or p in bomb_cells:
                break

    return c
    # # Проверяем, есть ли хотя бы одно препятствие в соседних клетках
    # for nearby_pos in nearby_positions:
    #     if nearby_pos in obstacles:
    #         return True
    #
    # return False

