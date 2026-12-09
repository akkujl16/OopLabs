from abc import ABC, abstractmethod
from typing import Optional

class Engine(ABC):  # абстрактный базовый класс двигателя
    __slots__ = ()

    @abstractmethod
    def start(self) -> str:  # абстрактный метод запуска двигателя
        pass

    @abstractmethod
    def fuel_type(self) -> str:  # абстрактный метод получения типа топлива
        pass


class ElectricEngine(Engine):  # подкласс электрического двигателя
    __slots__ = ()

    def start(self) -> str:  # реализация метода запуска электрического двигателя
        return "запуск электромотора"

    def fuel_type(self) -> str:  # реализация метода возврата типа питания
        return "электричество"


class DieselEngine(Engine):  # подкласс дизельного двигателя
    __slots__ = ()

    def start(self) -> str:  # реализация метода запуска дизельного двигателя
        return "запуск дизельного мотора"

    def fuel_type(self) -> str:  # реализация метода возврата типа топлива
        return "дизельное топливо"


class HybridEngine(Engine):  # подкласс гибридного двигателя
    __slots__ = ()

    def start(self) -> str:  # реализация метода запуска гибридного двигателя
        return "запуск гибридной установки"

    def fuel_type(self) -> str:  # реализация метода возврата типа топлива
        return "бензин и электричество"


class Vehicle(ABC):  # абстрактный базовый класс транспортного средства
    __slots__ = ("_model", "_engine")
    _model: str
    _engine: Engine

    def __init__(self, model: str, engine: Optional[Engine] = None) -> None:
        self._model = model
        if engine is None:
            self._engine = self._default_engine()
        else:
            self._engine = engine  # агрегация

    def _default_engine(self) -> Engine:  # защищенный метод создания двигателя по умолчанию
        return ElectricEngine()

    def replace_engine(self, new_engine: Engine) -> None:  # метод замены двигателя
        self._engine = new_engine

    @abstractmethod
    def describe(self) -> str:  # абстрактный метод описания транспорта
        pass


class GroundVehicle(Vehicle):  # промежуточный класс наземного транспорта
    __slots__ = ()


class WaterVehicle(Vehicle):  # промежуточный класс водного транспорта
    __slots__ = ()


class AirVehicle(Vehicle):  # промежуточный класс воздушного транспорта
    __slots__ = ()


class Car(GroundVehicle):  # конкретный класс автомобиля
    __slots__ = ()

    def describe(self) -> str:  # переопределение метода описания автомобиля
        return f"Автомобиль {self._model}: {self._engine.start()}, топливо — {self._engine.fuel_type()}"


class Ship(WaterVehicle):  # конкретный класс корабля
    __slots__ = ()

    def _default_engine(self) -> Engine:  # переопределение двигателя по умолчанию для корабля
        return DieselEngine()  # композиция

    def describe(self) -> str:  # переопределение метода описания корабля
        return f"Корабль {self._model}: {self._engine.start()}, топливо — {self._engine.fuel_type()}"


class Plane(AirVehicle):  # конкретный класс самолета
    __slots__ = ()

    def _default_engine(self) -> Engine:  # переопределение двигателя по умолчанию для самолета
        return HybridEngine()  # композиция

    def describe(self) -> str:  # переопределение метода описания самолета
        return f"Самолет {self._model}: {self._engine.start()}, топливо — {self._engine.fuel_type()}"


class Fleet:  # класс флота
    __slots__ = ("_vehicles",)
    _vehicles: list[Vehicle]

    def __init__(self) -> None:
        self._vehicles = []

    def add(self, vehicle: Vehicle) -> None:  # метод добавления транспорта во флот
        self._vehicles.append(vehicle)  # агрегация

    def print_all(self) -> list[str]:  # метод получения описаний всего транспорта во флоте
        descriptions: list[str] = [v.describe() for v in self._vehicles]  # формирование списка строк с описаниями
        for item in descriptions:
            print(item)
        return descriptions


car: Car = Car("Tesla")  # композиция
ship: Ship = Ship("Аврора")  # композиция
external_engine: HybridEngine = HybridEngine()
plane: Plane = Plane("Боинг 737", engine=external_engine)  # агрегация

fleet: Fleet = Fleet()
fleet.add(car)
fleet.add(ship)
fleet.add(plane)

print("Исходный состав транспорта:")
fleet.print_all()

new_diesel: DieselEngine = DieselEngine()
car.replace_engine(new_diesel)

print("\nПосле замены двигателя у автомобиля:")
fleet.print_all()

del fleet
print("\nПроверка жизни объектов после удаления флота:")
print(ship.describe())

# Легко ли добавить новое транспортное средство наследованием? Ответ: Да, на этом этапе добавить новый вид транспорта очень легко. Достаточно создать один новый класс-наследник и реализовать в нём метод describe().
# Сколько классов придётся создать при 3 приводах, 2 назначениях, 3 видах транспорта? Ответ: Придётся создать 18 конечных классов, не считая промежуточных базовых классов.
