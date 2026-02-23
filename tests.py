from mixins import JsonMixin, LoggableMixin, NotifiableMixin
from tasks import DevelopmentTask, Priority, Status, TaskBoard, TaskFactory


class SmartTask(DevelopmentTask, JsonMixin, LoggableMixin, NotifiableMixin):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        LoggableMixin.__init__(self)
        NotifiableMixin.__init__(self)

    def execute(self):
        self.log(f"Виконання розпочато: {self.title}")
        self.notify(f'Сповіщення: Завдання "{self.title}" виконується!')
        DevelopmentTask.execute(self)


def main():
    print("========== СТВОРЕННЯ ЗАВДАНЬ ==========")
    t1 = TaskFactory.create_task(
        "dev",
        title="Розробити API",
        description="Створити базові ендпоінти",
        priority=Priority.HIGH,
        repository="github.com/project",
        language="Python",
    )
    t2 = TaskFactory.create_task(
        "bug",
        title="Виправити login",
        description="Помилка авторизації",
        priority=Priority.CRITICAL,
        severity="critical",
        affected_module="auth",
    )
    t3 = TaskFactory.create_task(
        "review",
        title="Рев'ю модуля auth",
        description="Перевірити PR",
        priority=Priority.MEDIUM,
        reviewer="Олександр",
        pull_request_url="github.com/pr/12",
    )
    print(repr(t1))
    print(repr(t2))
    print(repr(t3))

    print("\n========== ДОШКА ЗАВДАНЬ ==========")
    board = TaskBoard("Sprint 1")
    board.add_task(t1)
    board.add_task(t2)
    board.add_task(t3)
    print(f'Дошка "{board.name}": {len(board)} завдань')

    print("\n========== СОРТУВАННЯ ЗА ПРІОРИТЕТОМ ==========")
    for i, task in enumerate(board.sorted_by_priority(), 1):
        print(f"{i}. [{task.priority.name}] {task.title}")

    print("\n========== КОНТЕКСТНИЙ МЕНЕДЖЕР ==========")
    with board as b:
        for task in b:
            print(f"Обробка завдання: @{task.id} {task.title} [{task.status.value}]")

    print("\n========== ФІЛЬТРАЦІЯ ==========")
    print(f"Завдання зі статусом TODO: {len(board.filter_by_status(Status.TODO))}")
    print(
        f"Завдання з пріоритетом HIGH: {len(board.filter_by_priority(Priority.HIGH))}"
    )

    print("\n========== СТАТИСТИКА ==========")
    print(board.statistics())

    print("\n========== ПЕРЕВІРКА ОПЕРАТОРІВ ==========")
    print(f"t1 == t2: {t1 == t2}")
    print(f"t1 < t2: {t1 < t2}")
    print(f"t1 in board: {t1 in board}")
    print(f"Перше завдання на дошці: {board[0].title}")

    print("\n========== SMART TASK ==========")
    smart = SmartTask(
        title="Розробити мікросервіс",
        description="Мікросервіс на FastAPI для обробки даних",
        priority=Priority.HIGH,
        repository="github.com/microservice",
        language="Python",
    )

    def print_notification(msg):
        print(msg)

    smart.subscribe(print_notification)
    smart.execute()

    print("\nЛоги:")
    for log in smart.get_logs():
        print(log)

    print("\nJSON:")
    json_data = smart.to_json()
    print(json_data)


if __name__ == "__main__":
    main()
