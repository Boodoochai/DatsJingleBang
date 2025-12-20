# Флаг для отслеживания, был ли уже применен bomb_delay

def activate_booster_range4_delay6k_armor(player_state):
    """
    Выбирает бустер по приоритету:
    1. Увеличиваем радиус бомбы до 4
    2. Один раз уменьшаем bomb_delay до 6000
    3. После этого вкачиваем броню
    """
    
    if player_state is None:
        return None
    
    state = player_state['state']
    available = player_state['available']
    points = state['points']
    
    activ = {'booster': 0}
    
    # Приоритет 1: Увеличиваем радиус бомбы до 4
    if state['bomb_range'] < 4:
        for booster in available:
            if booster['type'] == 'bomb_range' and points >= booster['cost']:
                activ['booster'] = 'bomb_range'
                return activ
    
    # Приоритет 2: Один раз уменьшаем bomb_delay (если >= 7000, максимальный 8000 -> делаем 7000)
    if state['bomb_delay'] >= 7000:
        for booster in available:
            if booster['type'] == 'bomb_delay' and points >= booster['cost']:
                activ['booster'] = 'bomb_delay'
            
                return activ
    
    # Приоритет 3: Вкачиваем броню
    for booster in available:
        if booster['type'] == 'armor' and points >= booster['cost']:
            activ['booster'] = 'armor'
            return activ
    
    # Если ничего не подошло
    return None

