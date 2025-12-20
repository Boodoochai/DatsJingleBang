import random
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

radius228 = 1

def activate_booster(player_state):
    # armor, bombs, bomb_range, armor, bombs, armor, view, bomb_delay, bombers
    global radius228
    activ = {'booster': 0}
    if player_state is None:
        logger.warning("activate_booster: player_state is None")
        return None
    radius228 = player_state['state']['bomb_range']
    
    # Логируем входные данные
    logger.info(f"activate_booster: state={player_state['state']}, available={player_state['available']}")
    
    # if player_state['state']['armor'] == 0:
    #     print(0 // 0)
    if player_state['state']['armor'] == 0:
        for i in player_state['available']:
            if i['type'] == 'armor' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'armor'
                logger.info(f"activate_booster: Активирован бустер 'armor' (armor=0)")
                return activ
    elif player_state['state']['bombs'] == 1:
        for i in player_state['available']:
            if i['type'] == 'bombs' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'bombs'
                logger.info(f"activate_booster: Активирован бустер 'bombs' (bombs=1)")
                return activ
    elif player_state['state']['bomb_range'] == 1:
        for i in player_state['available']:
            if i['type'] == 'bomb_range' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'bomb_range'
                radius228 += 1
                logger.info(f"activate_booster: Активирован бустер 'bomb_range' (bomb_range=1)")
                return activ
    elif player_state['state']['armor'] == 1:
        for i in player_state['available']:
            if i['type'] == 'armor' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'armor'
                logger.info(f"activate_booster: Активирован бустер 'armor' (armor=1)")
                return activ
    elif player_state['state']['bombs'] == 2:
        for i in player_state['available']:
            if i['type'] == 'bombs' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'bombs'
                logger.info(f"activate_booster: Активирован бустер 'bombs' (bombs=2)")
                return activ
    elif player_state['state']['armor'] == 2:
        for i in player_state['available']:
            if i['type'] == 'armor' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'armor'
                logger.info(f"activate_booster: Активирован бустер 'armor' (armor=2)")
                return activ
    elif player_state['state']['view'] == 5:
        for i in player_state['available']:
            if i['type'] == 'view' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'view'
                logger.info(f"activate_booster: Активирован бустер 'view' (view=5)")
                return activ
    elif player_state['state']['bomb_delay'] == 8000:
        for i in player_state['available']:
            if i['type'] == 'bomb_delay' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'bomb_delay'
                logger.info(f"activate_booster: Активирован бустер 'bomb_delay' (bomb_delay=8000)")
                return activ
    else:
        for i in player_state['available']:
            if i['type'] == 'bombers' and player_state['state']['points'] >= i['cost']:
                activ['booster'] = 'bombers'
                logger.info(f"activate_booster: Активирован бустер 'bombers' (else branch)")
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
    
    logger.info(f"activate_booster: Бустер не активирован, возвращаем {{'booster': 0}}")
    return activ