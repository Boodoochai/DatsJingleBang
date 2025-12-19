def activate_booster(player_state):
    activ = {'booster': 0}
    if 1 and len(player_state['available']) > 0 and player_state['state']['points'] >= player_state['available'][0]['cost']:
        activ['booster'] = player_state['available'][0]['type']
        return activ
    return None