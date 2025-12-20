import logging
import os
import time
import json
from collections import deque

from ServerRequestHandler import ServerRequestHandler
from datetime import datetime
from LogicHandler import LogicHandler
from Config import Config
from visualization.game_saver import add_frame_to_game
import keyboard

arena_log = logging.getLogger('moves_loger')

def extract_trailing_digits(s):
    result = ""
    for char in reversed(s):  # идём с конца
        if char.isdigit():
            result += char
        else:
            break
    return result[::-1]

def setup_logers(round_name: str):
    log_dir = round_name + '_logs'  # имя папки для логов

    # Создаем папку, если ее нет
    os.makedirs(log_dir, exist_ok=True)

    # Полные пути к файлам логов в этой папке

    arena_log_path = os.path.join(log_dir, 'arena.log')

    arena_log.setLevel(logging.INFO)
    arena_handler = logging.FileHandler(arena_log_path)
    arena_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
    arena_log.addHandler(arena_handler)

def clear_deq(deq):
    while len(deq) > 3:
        deq.popleft()

def do_cool_stuff(deq):
    if len(deq) < 3:
        return
    if time.time() - deq[0] < 1.05:
        time.sleep(max(0, 1.05 - (time.time() - deq[0])))

def start():
    is_test = Config.IS_TEST
    requester = ServerRequestHandler(production=not is_test)
    print("Created requester with IS_TEST =", is_test)

    # print(json.dumps(reg_info, indent=2, ensure_ascii=False))

    # handle rounds
    print("Запрос round info...")
    rounds_info = requester.get_rounds()
    print(rounds_info)
    while len(rounds_info["rounds"]) == 0:
        print("Now there are no rounds waiting")
        print(rounds_info)
        time.sleep(1)
        rounds_info = requester.get_rounds()

    next_round_time = None
    next_round_end_time = None
    next_round_name = None
    while next_round_time is None:
        cur_time = time.time()
        for cur_round in rounds_info["rounds"]:
            starts_at = datetime.fromisoformat(cur_round["startAt"].replace("Z", "+00:00")).timestamp()
            ends_at = datetime.fromisoformat(cur_round["endAt"].replace("Z", "+00:00")).timestamp()
            print(cur_round["name"])
            print("START:", cur_round["startAt"], starts_at)
            print("END:", cur_round["endAt"], ends_at)
            print("STATUS:", cur_round["status"])
            print("REPEAT:", cur_round["repeat"])

            if cur_round["status"] == "active":
                next_round_time = starts_at
                next_round_name = cur_round["name"]
                next_round_end_time = ends_at

            if (ends_at > cur_time) and (next_round_time is None or (starts_at < next_round_time)):
                next_round_time = starts_at
                next_round_name = cur_round["name"]
                next_round_end_time = ends_at
        # if (next_round_time is None):
        #     next_round_time = time.time()
        #     next_round_name = "1"

    print("NEXT ROUND TIME:", next_round_time)
    print("NEXT ROUND NAME:", next_round_name)
    print("CUR TIME:", time.time())
    print("WAITING FOR:", next_round_time - time.time(), "seconds")

    # Извлекаем номер раунда из имени и обновляем game_config.json
    round_number = extract_trailing_digits(next_round_name)
    if round_number:
        try:
            config_path = os.path.join('visualization', 'game_config.json')
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            config['game_number'] = int(round_number)
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            print(f"Обновлен номер игры в game_config.json: {round_number}")
        except Exception as e:
            print(f"Ошибка при обновлении game_config.json: {e}")

    setup_logers(next_round_name)

    while next_round_time - time.time() > 0.0:
        time.sleep(0.01)

    print('Игра началась')

    deq = deque()

    prev_boost_req = None
    last_move_req = time.time() - 1

    while True:
        if keyboard.is_pressed('q'):
            print("Выход по нажатию 'q'.")
            exit(0)
        print('-' * 40)
        round_st_time = time.time()

        # while time.time() - last_move_req < 0.51:
        #     time.sleep(0.51 - (time.time() - last_move_req))
        print("Получение арены...")
        st_time = time.time()
        do_cool_stuff(deq)
        arena = requester.get_arena()
        deq.append(time.time())
        clear_deq(deq)

        while arena is None:
            print("WARNING: arena is None!!!!!")
            do_cool_stuff(deq)
            arena = requester.get_arena()
            deq.append(time.time())
            clear_deq(deq)

        # print(json.dumps(arena, indent=2, ensure_ascii=False))

        print('Получение арены заняло:', time.time() - st_time, 'секунд.')

        arena_log.info(arena)

        add_frame_to_game(arena, extract_trailing_digits(next_round_name))

        logs = None
        # print("Получение логов...")
        # st_time = time.time()
        # do_cool_stuff(deq)
        # logs = requester.get_logs()
        # deq.append(time.time())
        # clear_deq(deq)
        # while logs is None:
        #     print("WARNING: logs is None!!!!!")
        #     do_cool_stuff(deq)
        #     logs = requester.get_logs()
        #     deq.append(time.time())
        #     clear_deq(deq)
        #
        # # log_log.info(logs)
        # # print(json.dumps(logs, indent=2, ensure_ascii=False))
        # print('Запрос логов занял:', time.time() - st_time, 'секунд.')

        boosters = None
        if prev_boost_req is None or time.time() - prev_boost_req >= 90:
            print("Получение boosters...")
            st_time = time.time()
            do_cool_stuff(deq)
            boosters = requester.get_booster()
            deq.append(time.time())
            clear_deq(deq)
            while boosters is None:
                print("WARNING: get_boosters is None!!!!!")
                do_cool_stuff(deq)
                boosters = requester.get_booster()
                deq.append(time.time())
                clear_deq(deq)

            # log_log.info(logs)
            # print(json.dumps(logs, indent=2, ensure_ascii=False))
            print('Запрос boosters занял:', time.time() - st_time, 'секунд.')
            if boosters["state"]["points"] > 0:
                prev_boost_req = st_time

        print('Вычилсение ходов...')
        st_time = time.time()
        moves, booster = LogicHandler.do_logic(arena, logs, boosters)
        print('Вычилсение ходов заняло:', time.time() - st_time, 'секунд.')

        # moves_log.info(moves)
        print("Отправка ходов...")
        st_time = time.time()
        do_cool_stuff(deq)
        response = requester.send_moves(moves)
        last_move_req = time.time()
        deq.append(time.time())
        clear_deq(deq)
        if response is None:
            print("ERROR: send moves returns None!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        # print(json.dumps(response, indent=2, ensure_ascii=False))
        print('Отпрака ходов заняла:', time.time() - st_time, 'секунд.')

        if booster is not None:
            print("Отправка бустера...")
            st_time = time.time()
            do_cool_stuff(deq)
            response = requester.send_booster(booster)
            deq.append(time.time())
            clear_deq(deq)
            if response is None:
                print("ERROR: send booster returns None!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
            # print(json.dumps(response, indent=2, ensure_ascii=False))
            print('Отпрака бустера заняла:', time.time() - st_time, 'секунд.')

        # print("Сохранение карты")
        # st_time = time.time()
        # save_game_state.save_game_state(arena, cur_round[15:])
        # # save_game_state.save_game_state(arena, cur_round[17:])
        # print('Сохранение карты заняло:', st_time - time.time(), 'секунд.')

        print()
        round_duration = time.time() - round_st_time
        print('На ход потрачено:', round_duration, 'секунд.')
        print('Текущий счёт:', arena['raw_score'])
        print('-' * 40)
        if time.time() > next_round_end_time:
            return

def main():
    while True:
        start()

if __name__ == "__main__":
    main()