from Config import Config
import requests

class ServerRequestHandler:
    def __init__(self, production: bool = False):
        self.api_key = Config.API_KEY
        self.base_url = Config.SERVER_URL if production else Config.TEST_SERVER_URL
        self.session = requests.Session()
        # self.session.headers.update({"X-Auth-Token": self.api_key, "Content-Type": "application/json"})
        self.headers = {
            "X-Auth-Token": self.api_key,
            "Content-Type": "application/json"
        }

    def get_rounds(self):
        url = f"{self.base_url}/api/rounds"
        resp = self.session.get(url, headers=self.headers)

        if resp.status_code != 200:
            print("Ошибка при запросе rounds")
            print(resp.content)
            return None

        # resp.raise_for_status()
        return resp.json()

    def get_arena(self):
        url = f"{self.base_url}/api/arena"
        resp = self.session.get(url, headers=self.headers)

        if resp.status_code != 200:
            print("Ошибка при запросе арены")
            print(resp.content)
            return None

        # resp.raise_for_status()
        return resp.json()

    def get_booster(self):
        url = f"{self.base_url}/api/booster"
        resp = self.session.get(url, headers=self.headers)

        if resp.status_code != 200:
            print("Ошибка при запросе booster")
            print(resp.content)
            return None

        # resp.raise_for_status()
        return resp.json()

    def get_logs(self):
        """Получить логи игрока."""
        url = f"{self.base_url}/api/logs"
        resp = self.session.get(url, headers=self.headers)

        if resp.status_code != 200:
            print("Ошибка при запросе логов")
            print(resp.content)
            # exit(1)

        # resp.raise_for_status()
        return resp.json()

    def send_moves(self, bombers: list):
        url = f"{self.base_url}/api/move"
        # payload = {"moves": moves}
        payload = bombers
        resp = self.session.post(url, json=payload, headers=self.headers)

        if resp.status_code != 200:
            print("Ошибка при отпраке move")
            print(resp.content)
            print(bombers)
            return None
            # exit(1)

        # resp.raise_for_status()
        return resp.json()

    def send_booster(self, booster: int):
        url = f"{self.base_url}/api/booster"
        # payload = {"moves": moves}
        payload = booster
        resp = self.session.post(url, json=payload, headers=self.headers)

        if resp.status_code != 200:
            print("Ошибка при отпраке booster")
            print(resp.content)
            return None
            # exit(1)

        # resp.raise_for_status()
        return resp.json()