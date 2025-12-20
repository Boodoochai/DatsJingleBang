import random

radius228 = 1

def activate_booster(player_state):
    # armor, bombs, bomb_range, armor, bombs, armor, view, bomb_delay, bombers
    global radius228
    activ = {'booster': 0}
    if player_state is None:
        return None
    
    print(player_state)
    radius228 = player_state['state']['bomb_range']
    # if player_state['state']['armor'] == 0:
    #     print(0 // 0)
    if player_state['state']['armor'] == 0:
        for i in player_state['available']:
            if i['type'] == 'armor' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'armor'
                return activ
    elif player_state['state']['bombs'] == 1:
        for i in player_state['available']:
            if i['type'] == 'bomb_count' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'bomb_count'
                return activ
    elif player_state['state']['bomb_range'] == 1:
        for i in player_state['available']:
            if i['type'] == 'bomb_range' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'bomb_range'
                radius228 += 1
                return activ
    elif player_state['state']['armor'] == 1:
        for i in player_state['available']:
            if i['type'] == 'armor' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'armor'
                return activ
    elif player_state['state']['bombs'] == 2:
        for i in player_state['available']:
            if i['type'] == 'bomb_count' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'bomb_count'
                return activ
    elif player_state['state']['armor'] == 2:
        for i in player_state['available']:
            if i['type'] == 'armor' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'armor'
                return activ
    elif player_state['state']['view'] == 5:
        for i in player_state['available']:
            if i['type'] == 'vision' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'vision'
                return activ
    elif player_state['state']['bomb_delay'] == 8000:
        for i in player_state['available']:
            if i['type'] == 'bomb_delay' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'bomb_delay'
                return activ
    elif player_state['state']['view'] == 7:
        for i in player_state['available']:
            if i['type'] == 'vision' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'vision'
                return activ
    elif player_state['state']['view'] == 9:
        for i in player_state['available']:
            if i['type'] == 'vision' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'vision'
                return activ

    # random.shuffle(player_state['available'])
    # for i in player_state['available']:
    #     if (i['type'] == 'bomb_range' or i['type'] == 'armor') and \
    #             player_state['state']['points'] >= i['cost']:
    #         if i['type'] == 'bomb_range':
    #             radius228 = player_state['state']['bomb_range'] + 1
    #         activ['booster'] = i['type']
    #         return activ
    # if 1 and len(player_state['available']) > 0 and player_state['state']['points'] >= player_state['available'][0]['cost']:
    #     activ['booster'] = player_state['available'][0]['type']
    #     return activ
    return None
