import random
from ObstacleChecker import has_obstacle_nearby
from EnemyChecker import has_enemy_or_mob_nearby
from ObstacleDistanceFinder import find_nearest_obstacle_distance, find_nearest_safe_distance, is_cell_very_scary

def is_cell_scary(x, y, bombs):
    for i in bombs:
        if (x == i['pos'][0] or y == i['pos'][1]) and abs(x - i['pos'][0]) + abs(y - i['pos'][1]) <= i['range'] and i['timer'] <= 2:
            return True
    return False

def dist_to_others(x, y, bombers):
    s = 0
    for j in bombers:
        if j['alive']:
            s += abs(x - j['pos'][0]) + abs(y - j['pos'][1])
    return s

def make_move(game_state):
    obstacles = game_state['arena']['obstacles']
    ob = [i for i in obstacles]
    walls = game_state['arena']['walls']
    bombs = game_state['arena']['bombs']
    bomb_cells = [i['pos'] for i in bombs]
    enemies = game_state.get('enemies', [])
    mobs = game_state.get('mobs', [])
    move = {'bombers': []}
    napr = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    for i in game_state['bombers']:
        if is_cell_very_scary(*i['pos'], bombs):
            if i['can_move']:
                move['bombers'].append({'bombs': [], 'id': i['id'], 'path': []})
                nnapr = []
                for j in napr:
                    nx = i['pos'][0] + j[0]
                    ny = i['pos'][1] + j[1]
                    dist = find_nearest_safe_distance([nx, ny], game_state)
                    if dist is None:
                        dist = 100000
                    nnapr.append((dist, j))
                nnapr.sort()
                for j in nnapr:
                    x = i['pos'][0] + j[1][0]
                    y = i['pos'][1] + j[1][1]
                    if 1 <= x <= game_state['map_size'][0] and 1 <= y <= game_state['map_size'][1] \
                            and [x, y] not in obstacles and [x, y] not in walls and [x,
                                                                                     y] not in bomb_cells and not is_cell_very_scary(
                        x, y, bombs):
                        mx, my = i['pos'][0], i['pos'][1] + j[1][1]
                        mx2, my2 = i['pos'][0] + j[1][0], i['pos'][1]
                        if [mx, my] not in obstacles and [mx, my] not in walls and [mx, my] not in bomb_cells:
                            move['bombers'][-1]['path'].append([mx, my])
                            move['bombers'][-1]['path'].append([x, y])
                            move_made = True
                            break
                        elif [mx2, my2] not in obstacles and [mx2, my2] not in walls and [mx2, my2] not in bomb_cells:
                            move['bombers'][-1]['path'].append([mx2, my2])
                            move['bombers'][-1]['path'].append([x, y])
                            move_made = True
                            break
        elif len(obstacles):
            random.shuffle(napr)
            # Сортируем направления по расстоянию до ближайшего препятствия через BFS
            nnapr = []
            for j in napr:
                next_x = i['pos'][0] + j[0]
                next_y = i['pos'][1] + j[1]
                # Вычисляем расстояние до ближайшего препятствия для этой клетки
                distance, point = find_nearest_obstacle_distance([next_x, next_y], game_state)
                if distance is None:
                    distance = 100000  # Если препятствие не найдено, используем большое значение
                nnapr.append((has_obstacle_nearby([next_x, next_y], ob, walls, bomb_cells), -distance, random.randint(0, 10), j, point))
            nnapr.sort(reverse=True)
            move['bombers'].append({'bombs': [], 'id': i['id'], 'path': []})
            # Флаг для отслеживания, был ли сделан ход
            move_made = False
            if i['can_move']:
                for j in nnapr:
                    x = i['pos'][0] + j[3][0]
                    y = i['pos'][1] + j[3][1]
                    if 1 <= x <= game_state['map_size'][0] and 1 <= y <= game_state['map_size'][1]\
                        and [x, y] not in obstacles and [x, y] not in walls and [x, y] not in bomb_cells and not is_cell_very_scary(x, y, bombs):
                        mx, my = i['pos'][0], i['pos'][1] + j[3][1]
                        mx2, my2 = i['pos'][0] + j[3][0], i['pos'][1]
                        if [mx, my] not in obstacles and [mx, my] not in walls and [mx, my] not in bomb_cells:
                            move['bombers'][-1]['path'].append([mx, my])
                            move['bombers'][-1]['path'].append([x, y])
                            if j[4] in obstacles:
                                obstacles.remove(j[4])
                            walls.append(j[4])
                            move_made = True
                            break
                        elif [mx2, my2] not in obstacles and [mx2, my2] not in walls and [mx2, my2] not in bomb_cells:
                            move['bombers'][-1]['path'].append([mx2, my2])
                            move['bombers'][-1]['path'].append([x, y])
                            if j[4] in obstacles:
                                obstacles.remove(j[4])
                            walls.append(j[4])
                            move_made = True
                            break
            # Ставим бомбу только если был сделан ход И рядом есть препятствие ИЛИ враг/моб
            if (move_made and
                i['bombs_available'] > 0 and
                i['pos'] not in bombs and
                (has_obstacle_nearby(i['pos'], ob, walls, bomb_cells) > 0 or
                 has_enemy_or_mob_nearby(i['pos'], enemies, mobs))):
                move['bombers'][-1]['bombs'].append(i['pos'])
        else:
            random.shuffle(napr)
            # Сортируем направления по расстоянию до ближайшего препятствия через BFS
            nnapr = []
            for j in napr:
                next_x = i['pos'][0] + j[0]
                next_y = i['pos'][1] + j[1]
                # Вычисляем расстояние до ближайшего препятствия для этой клетки
                distance = dist_to_others(next_x, next_y, game_state['bombers'])
                if distance is None:
                    distance = 100000  # Если препятствие не найдено, используем большое значение
                nnapr.append((distance, random.randint(0, 10), j))
            nnapr.sort(reverse=True)
            move['bombers'].append({'bombs': [], 'id': i['id'], 'path': []})
            # Флаг для отслеживания, был ли сделан ход
            move_made = False
            if i['can_move']:
                if nnapr[0][0] != nnapr[-1][0]:
                    for j in nnapr:
                        x = i['pos'][0] + j[2][0]
                        y = i['pos'][1] + j[2][1]
                        if 1 <= x <= game_state['map_size'][0] and 1 <= y <= game_state['map_size'][1] \
                                and [x, y] not in obstacles and [x, y] not in walls and [x,
                                                                                         y] not in bomb_cells and not is_cell_very_scary(
                            x, y, bombs):
                            mx, my = i['pos'][0], i['pos'][1] + j[2][1]
                            mx2, my2 = i['pos'][0] + j[2][0], i['pos'][1]
                            if [mx, my] not in obstacles and [mx, my] not in walls and [mx, my] not in bomb_cells:
                                move['bombers'][-1]['path'].append([mx, my])
                                move['bombers'][-1]['path'].append([x, y])
                                move_made = True
                                break
                            elif [mx2, my2] not in obstacles and [mx2, my2] not in walls and [mx2, my2] not in bomb_cells:
                                move['bombers'][-1]['path'].append([mx2, my2])
                                move['bombers'][-1]['path'].append([x, y])
                                move_made = True
                                break
                else:
                    for j in [(1, 0), (0, 1), (0, -1), (-1, 0)]:
                        x = i['pos'][0] + j[0]
                        y = i['pos'][1] + j[1]
                        if 1 <= x <= game_state['map_size'][0] and 1 <= y <= game_state['map_size'][1] \
                                and [x, y] not in obstacles and [x, y] not in walls and [x,
                                                                                         y] not in bomb_cells and not is_cell_very_scary(
                            x, y, bombs):
                            mx, my = i['pos'][0], i['pos'][1] + j[1]
                            mx2, my2 = i['pos'][0] + j[0], i['pos'][1]
                            if [mx, my] not in obstacles and [mx, my] not in walls and [mx, my] not in bomb_cells:
                                move['bombers'][-1]['path'].append([mx, my])
                                move['bombers'][-1]['path'].append([x, y])
                                move_made = True
                                break
                            elif [mx2, my2] not in obstacles and [mx2, my2] not in walls and [mx2, my2] not in bomb_cells:
                                move['bombers'][-1]['path'].append([mx2, my2])
                                move['bombers'][-1]['path'].append([x, y])
                                move_made = True
                                break
            # Ставим бомбу только если был сделан ход И рядом есть препятствие ИЛИ враг/моб
            if (move_made and
                    i['bombs_available'] > 0 and
                    i['pos'] not in bombs and
                    (has_obstacle_nearby(i['pos'], ob, walls, bomb_cells) > 0 or
                     has_enemy_or_mob_nearby(i['pos'], enemies, mobs))):
                move['bombers'][-1]['bombs'].append(i['pos'])
    return move