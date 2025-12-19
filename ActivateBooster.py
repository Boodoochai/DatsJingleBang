def activate_booster(player_state):
    activ = {'booster': 0}
    for i in player_state['available']:
        if (player_state['available'][i]['type'] == 'speed' or player_state['available'][i]['type'] == 'bomb_range') and \
                player_state['state']['points'] >= player_state['available'][0]['cost']:
            activ['booster'] = player_state['available'][i]['type']
            return activ
    # if 1 and len(player_state['available']) > 0 and player_state['state']['points'] >= player_state['available'][0]['cost']:
    #     activ['booster'] = player_state['available'][0]['type']
    #     return activ
    return None