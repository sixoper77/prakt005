from abc import ABC, abstractmethod
from datetime import datetime

from enums import Priority, Status


class BaseTask(ABC):
    count_id = 0

    def __init__(self, title: str, description: str, priority: int):
        self.title = title
        self.description = description
        self.priority = priority
        BaseTask.count_id += 1
        self.id = BaseTask.count_id
        self._created_at = datetime.now()
        self._status = Status.TODO

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, title):
        if 0 < len(title.strip()) <= 100:
            self._title = title
        else:
            raise ValueError("Рядок не повинен бути пустим або довшим за 100 символів")

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, status):
        transactions = {
            Status.TODO: [Status.IN_PROGRESS, Status.CANCELLED],
            Status.IN_PROGRESS: [Status.DONE, Status.CANCELLED],
            Status.DONE: [],
            Status.CANCELLED: [],
        }
        if status not in transactions[self._status]:
            raise ValueError(
                f"Неможливо переключити {self._status.value} на {status.value}"
            )
        self._status = status

    @abstractmethod
    def execute(self): ...

    def __str__(self):
        return f"{self.id} {self.title} {self.description} {self.priority} {self._status} {self._created_at}"

    def __repr__(self):
        return f"{self.__class__.__name__}(id={self.id}, title='{self.title}', priority={self.priority.name})"

    def __eq__(self, other):
        if isinstance(other, BaseTask):
            return self.priority.value == other.priority.value
        return False

    def __lt__(self, other):
        if isinstance(other, BaseTask):
            return self.priority.value < other.priority.value
        return False

    def __len__(self):
        return len(self.description)


class DevelopmentTask(BaseTask):
    def __init__(
        self,
        title: str,
        description: str,
        priority: str,
        repository: str,
        language: str,
    ):
        super().__init__(title, description, priority)

        self.repository = repository
        self.language = language

    def execute(self):
        print(f"Початок розробки на {self.language} у репозиторії {self.repository}")

    def estimate_hours(self):
        return 5


class BugFixTask(BaseTask):
    def __init__(
        self,
        title,
        description,
        priority,
        severity: str,
        affected_module: str,
    ):
        super().__init__(title, description, priority)
        self.severity = severity
        self.affected_module = affected_module

    def execute(self):
        print(
            f"Початок вирпавлення помилки в модулі {self.affected_module}.Рівень {self.severity}"
        )

    def is_critical(self) -> bool:
        return self.severity.lower() == "critical" or self.priority == Priority.CRITICAL


class ReviewTask(BaseTask):
    def __init__(
        self,
        title,
        description,
        priority,
        reviewer: str,
        pull_request_url: str,
    ):
        super().__init__(title, description, priority)
        self.reviewer = reviewer
        self.pull_request_url = pull_request_url

    def execute(self):
        print(
            f"Початок ревью.Ревьюєр {self.reviewer} Пулл реквест {self.pull_request_url}"
        )

    def approve(self):
        print("Код схвалено")


class TaskBoard:
    def __init__(self, name: str):
        self.tasks = []
        self.name = name

    def add_task(self, task: BaseTask):
        self.tasks.append(task)

    def get_task(self, task_id: int):
        for task in self.tasks:
            if task.id == task_id:
                return task

    def remove_task(self, task_id: int):
        task = self.get_task(task_id)
        if task:
            self.tasks.remove(task)

    def filter_by_status(self, status: Status) -> list[BaseTask]:
        return list(filter(lambda s: s.status == status, self.tasks))

    def filter_by_priority(self, priority: Priority) -> list[BaseTask]:
        return list(filter(lambda s: s.priority == priority, self.tasks))

    def sorted_by_priority(self) -> list[BaseTask]:
        return sorted(self.tasks, key=lambda s: s.priority.value, reverse=True)

    def statistics(self) -> dict:
        status_dict = {status.value: 0 for status in Status}
        for task in self.tasks:
            status_dict[task.status.value] += 1
        return status_dict

    def __len__(self):
        return len(self.tasks)

    def __getitem__(self, index):
        return self.tasks[index]

    def __iter__(self):
        return iter(self.tasks)

    def __contains__(self, task):
        return task in self.tasks

    def __enter__(self):
        print(f" Відкрито дошку {self.name}")
        return self

    def __exit__(self, exc_type, exc, tb):
        print(f"Закрито дошку {self.name}")
        return False


class TaskFactory:
    @staticmethod
    def create_task(task_type: str, **kwargs) -> BaseTask:
        if task_type == "dev":
            return DevelopmentTask(**kwargs)
        elif task_type == "bug":
            return BugFixTask(**kwargs)
        elif task_type == "review":
            return ReviewTask(**kwargs)
        else:
            raise ValueError(f"Невідомий тип {task_type}")

    @classmethod
    def create_from_dict(cls, data: dict) -> BaseTask:
        task_type = data.pop("task_type")
        return cls.create_task(task_type, **data)
