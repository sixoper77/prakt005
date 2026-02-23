import json
from datetime import datetime


class JsonMixin:
    def to_json(self, indent: int = 2) -> str:
        data = {k: v for k, v in self.__dict__.items() if not k.startswith("_")}
        for k, v in data.items():
            if hasattr(v, "value"):
                data[k] = v.value
        return json.dumps(data, ensure_ascii=False, indent=indent)

    @classmethod
    def from_json(cls, json_str: str):
        data = json.loads(json_str)
        return cls(**data)


class LoggableMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._log = []

    def log(self, message: str):
        entry = f"[{datetime.now().strftime('%H:%M:%S')}] {message}"
        self._log.append(entry)
        print(entry)

    def get_logs(self) -> list[str]:
        return self._log

    def clear_logs(self):
        self._log.clear()


class NotifiableMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._subscribers = []

    def subscribe(self, callback: callable):
        if callback not in self._subscribers:
            self._subscribers.append(callback)

    def unsubscribe(self, callback: callable):
        if callback in self._subscribers:
            self._subscribers.remove(callback)

    def notify(self, message: str):
        for callback in self._subscribers:
            callback(message)
