from Config import Config

def has_enemy_or_mob_nearby(pos, enemies, mobs, detection_range=None):
    """
    Проверяет, есть ли враг или моб рядом с позицией в пределах заданного расстояния.
    
    Args:
        pos: [x, y] - позиция бомбера
        enemies: список врагов в формате [{"id": "e1", "pos": [x, y]}, ...]
        mobs: список мобов в формате [{"id": "m1", "pos": [x, y], "type": "ghost"}, ...]
        detection_range: радиус обнаружения (по умолчанию из Config.ENEMY_DETECTION_RANGE)
    
    Returns:
        bool: True если в пределах detection_range есть хотя бы один враг или моб, False иначе
    """
    if detection_range is None:
        detection_range = Config.ENEMY_DETECTION_RANGE
    
    x, y = pos[0], pos[1]
    
    # Проверяем всех врагов
    for enemy in enemies:
        if not enemy.get('alive', True):  # Пропускаем неживых врагов, если есть поле alive
            continue
        enemy_pos = enemy['pos']
        distance = abs(x - enemy_pos[0]) + abs(y - enemy_pos[1])  # Манхэттенское расстояние
        if distance <= detection_range:
            return True
    
    # Проверяем всех мобов
    for mob in mobs:
        mob_pos = mob['pos']
        distance = abs(x - mob_pos[0]) + abs(y - mob_pos[1])  # Манхэттенское расстояние
        if distance <= detection_range:
            return True
    
    return False
