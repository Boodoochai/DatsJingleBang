import random

def activate_booster(player_state):
    activ = {'booster': 0}
    if player_state is None:
        return None
    random.shuffle(player_state['available'])
    for i in player_state['available']:
        if (i['type'] == 'bomb_range' or i['type'] == 'armor') and \
                player_state['state']['points'] >= i['cost']:
            activ['booster'] = i['type']
            return activ
    # if 1 and len(player_state['available']) > 0 and player_state['state']['points'] >= player_state['available'][0]['cost']:
    #     activ['booster'] = player_state['available'][0]['type']
    #     return activ
    return None