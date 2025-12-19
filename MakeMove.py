import random
from ObstacleChecker import has_obstacle_nearby
from EnemyChecker import has_enemy_or_mob_nearby

def is_cell_scary(x, y, bombs):
    for i in bombs:
        if (x == i['pos'][0] or y == i['pos'][1]) and abs(x - i['pos'][0]) + abs(y - i['pos'][1]) <= i['range'] and i['timer'] <= 2:
            return True
    return False

def make_move(game_state):
    obstacles = game_state['arena']['obstacles']
    walls = game_state['arena']['walls']
    bombs = game_state['arena']['bombs']
    bomb_cells = [i['pos'] for i in bombs]
    enemies = game_state.get('enemies', [])
    mobs = game_state.get('mobs', [])
    move = {'bombers': []}
    napr = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    for i in game_state['bombers']:
        random.shuffle(napr)
        random.shuffle(obstacles)
        if len(obstacles):
            near = obstacles[0]
            for j in obstacles:
                if abs(i['pos'][0] - j[0]) + abs(i['pos'][1] - j[1]) < abs(i['pos'][0] - near[0]) + abs(i['pos'][1] - near[1]):
                    near = j
        else:
            near = i['pos']
        nnapr = [(abs(i['pos'][0] + j[0] - near[0]) + abs(i['pos'][1] + j[1] - near[1]), j) for j in napr]
        nnapr.sort()
        move['bombers'].append({'bombs': [], 'id': i['id'], 'path': []})
        # Ставим бомбу если рядом есть препятствие ИЛИ враг/моб
        if (i['bombs_available'] > 0 and 
            i['pos'] not in bombs and 
            (has_obstacle_nearby(i['pos'], obstacles) or 
             has_enemy_or_mob_nearby(i['pos'], enemies, mobs))):
            move['bombers'][-1]['bombs'].append(i['pos'])
        if i['can_move']:
            for j in nnapr:
                x = i['pos'][0] + j[1][0]
                y = i['pos'][1] + j[1][1]
                if 1 <= x <= game_state['map_size'][0] and 1 <= y <= game_state['map_size'][1]\
                    and [x, y] not in obstacles and [x, y] not in walls and [x, y] not in bomb_cells and not is_cell_scary(x, y, bombs):
                    mx, my = i['pos'][0], i['pos'][1] + j[1][1]
                    if [mx, my] not in obstacles and [mx, my] not in walls and [mx, my] not in bomb_cells:
                        move['bombers'][-1]['path'].append([mx, my])
                        move['bombers'][-1]['path'].append([x, y])
                    else:
                        move['bombers'][-1]['path'].append([i['pos'][0] + j[1][0], i['pos'][1]])
                        move['bombers'][-1]['path'].append([x, y])
                    break
    return move