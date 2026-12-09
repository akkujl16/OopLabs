from collections import deque
from typing import Protocol #, Self


class DataReceiver(Protocol):  # протокол приемника данных
    def consume(self, metric_name: str, current_value: float, trend: str) -> None:
        ...


class DataStream:  # класс диспетчера потока данных
    def __init__(self, history_size: int = 5) -> None:
        self._history: deque[float] = deque(maxlen=history_size)  # очередь с ограничением длины для хранения последних значений
        self._receivers: list[DataReceiver] = []  # список зарегистрированных приемников данных

    def __rshift__(self, receiver: DataReceiver) -> "DataStream":  # магический метод оператора >> для подписки приемника
        if receiver not in self._receivers:
            self._receivers.append(receiver)  # добавление приемника в список подписчиков
        return self

    def __lshift__(self, receiver: DataReceiver) -> "DataStream":  # магический метод оператора << для отписки приемника
        if receiver in self._receivers:
            self._receivers.remove(receiver)
        return self

    def broadcast(self, metric_name: str, new_value: float) -> None:  # метод рассылки нового значения всем подписчикам
        if not self._history:
            trend: str = "STABLE"
        else:
            prev_value: float = self._history[-1]  # получение последнего записанного значения из истории
            if new_value > prev_value:
                trend = "UP"
            elif new_value < prev_value:
                trend = "DOWN"
            else:
                trend = "STABLE"

        self._history.append(new_value)

        for receiver in self._receivers:  # цикл по всем подписанным приемникам
            receiver.consume(metric_name, new_value, trend)


class ConsoleDashboard:  # класс консольной панели мониторинга
    def consume(self, metric_name: str, current_value: float, trend: str) -> None:
        print(f"[Панель] Метрика: {metric_name} | Значение: {current_value} | Направление: {trend}")


class ThresholdGuard:  # класс контроля критического порога
    def __init__(self, limit: float) -> None:
        self._limit: float = limit

    def consume(self, metric_name: str, current_value: float, trend: str) -> None:  # метод проверки превышения порога
        if current_value > self._limit and trend == "UP":
            print(f"[Внимание] Метрика {metric_name} превысила порог {self._limit} (текущее: {current_value})")


class MetricTracker:  # класс источника метрик с автоматической отправкой обновлений
    def __init__(self, metric_name: str, initial_value: float = 0.0) -> None:
        self._metric_name: str = metric_name
        self._load: float = initial_value  # начального значения нагрузки
        self.stream: DataStream = DataStream()  # создание экземпляра диспетчера потока внутри трекера

    @property
    def load(self) -> float:  # метод чтения текущего значения нагрузки
        return self._load

    @load.setter
    def load(self, new_value: float) -> None:  # метод изменения значения нагрузки с авто-рассылкой
        self._load = new_value
        self.stream.broadcast(self._metric_name, new_value)  # автоматическая отправка обновления в поток данных


tracker: MetricTracker = MetricTracker("CPU_Load")
dashboard: ConsoleDashboard = ConsoleDashboard()
guard: ThresholdGuard = ThresholdGuard(limit=80)

tracker.stream >> dashboard >> guard  # подключение панели и сторожа к потоку через оператор >>

print(" Начало мониторинга ")
tracker.load = 50  # тренд STABLE
tracker.load = 75  # тренд UP, порог не превышен
tracker.load = 85  # тренд UP, срабатывает тревога сторожа
tracker.load = 82  # тренд DOWN, сторож молчит несмотря на > 80
tracker.load = 88  # тренд снова UP, сторож срабатывает

tracker.stream << guard  # отключение сторожа от потока данных через оператор <<

print("\n После отключения ThresholdGuard ")
tracker.load = 95  # выводит только панель, сторож больше не реагирует
