import random
from ObstacleChecker import has_obstacle_nearby

def make_move(game_state):
    obstacles = game_state['arena']['obstacles']
    walls = game_state['arena']['walls']
    bombs = game_state['arena']['bombs']
    move = {'bombers': []}
    napr = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    for i in game_state['bombers']:
        random.shuffle(napr)
        move['bombers'].append({'bombs': [], 'id': i['id'], 'path': []})
        # Ставим бомбу только если рядом есть препятствие
        if (i['bombs_available'] > 0 and 
            i['pos'] not in bombs and 
            has_obstacle_nearby(i['pos'], obstacles)):
            move['bombers'][-1]['bombs'].append(i['pos'])
        if i['can_move']:
            for j in napr:
                x = i['pos'][0] + j[0]
                y = i['pos'][1] + j[1]
                if 1 <= x <= game_state['map_size'][0] and 1 <= y <= game_state['map_size'][1]\
                    and [x, y] not in obstacles and [x, y] not in walls and [x, y] not in bombs:
                    move['bombers'][-1]['path'].append([x, y])
                    break
    return move