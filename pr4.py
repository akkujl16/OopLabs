from __future__ import annotations
from abc import ABC, abstractmethod
from collections.abc import Callable
#from typing import Self
import sympy


class IntegralCalcer(ABC):  # абстрактный базовый класс вычислителя интегралов
    __slots__ = ()  # запрет создания словаря атрибутов __dict__

    @abstractmethod
    def calc(self, f: object, a: float, b: float) -> float:  # абстрактный метод вычисления интеграла
        pass

    def __str__(self) -> str:  # метод строкового представления для пользователя
        return f"Калькулятор интегралов ({self.__class__.__name__})"

    def __repr__(self) -> str:  # метод официального строкового представления объекта
        return f"{self.__class__.__name__}()"

    @classmethod
    def from_config(cls, config: dict) -> "IntegralCalcer":  # альтернативный конструктор из словаря конфигурации
        return cls(**config)

    def _validate_bounds(self, a: float, b: float) -> None:  # защищенный метод проверки границ интегрирования
        if not (a < b):
            raise ValueError("Нижний предел интегрирования должен быть строго меньше верхнего")


class RectangularCalcer(IntegralCalcer):  # подкласс для метода средних прямоугольников
    __slots__ = ("_n",)  # кортеж из 1 атрибута
    _n: int  # количество разбиений

    def __init__(self, n: int) -> None:
        if n <= 0:
            raise ValueError("Количество разбиений n должно быть больше нуля")
        self._n = n

    def __repr__(self) -> str:  # переопределение метода официального строкового представления
        return f"{self.__class__.__name__}(n={self._n})"

    def calc(self, f: Callable[[float], float], a: float, b: float) -> float:  # функция для подсчета площади под графиком
        self._validate_bounds(a, b)  # проверка что начало отрезка меньше конца
        h: float = (b - a) / self._n  # ширина одной полоски
        total: float = 0.0  # общая сумма высот всех столбиков
        for i in range(self._n):
            mid: float = a + (i + 0.5) * h  # поиск середины текущей полоски
            total += f(mid)  # вычисление высоты графика в середине и добавление к общей сумме
        return total * h  # умножение суммы высот на ширину полоски для получения общей площади


class SimpsonCalcer(IntegralCalcer):  # подкласс для метода Симпсона
    __slots__ = ("_n",)
    _n: int

    def __init__(self, n: int) -> None:
        if n <= 0 or n % 2 != 0:
            raise ValueError("Количество разбиений n должно быть положительным четным числом")
        self._n = n

    def __repr__(self) -> str:  # переопределение метода официального строкового представления
        return f"{self.__class__.__name__}(n={self._n})"

    def calc(self, f: Callable[[float], float], a: float, b: float) -> float:  # метод вычисления интеграла по формуле Симпсона
        self._validate_bounds(a, b)
        h: float = (b - a) / self._n  # вычисление шага разбиения отрезка
        total: float = f(a) + f(b)  # инициализация суммы значениями функции на концах отрезка
        for i in range(1, self._n):  # цикл по внутренним узлам сетки
            x: float = a + i * h  # вычисление координаты текущего узла
            weight: int = 4 if i % 2 != 0 else 2  # определение весового коэффициента в зависимости от четности индекса
            total += weight * f(x)  # прибавление взвешенного значения функции к общей сумме
        return total * (h / 3.0)  # умножение суммы на треть шага и возврат результата


class AnalyticCalcer(IntegralCalcer):  # подкласс для аналитического интегрирования
    __slots__ = ("_symbol",)
    _symbol: str

    def __init__(self, symbol: str = "x") -> None:
        self._symbol = symbol

    def __repr__(self) -> str:  # переопределение метода официального строкового представления
        return f"{self.__class__.__name__}(symbol={self._symbol!r})"

    def calc(self, f: sympy.Expr | str, a: float, b: float) -> float:  # метод аналитического вычисления интеграла
        self._validate_bounds(a, b)
        if isinstance(f, str):  # проверка является ли f обычным текстом
            expr: sympy.Expr = sympy.sympify(f)  # перевод текста в математическую формулу
        else:  # уже готовая формула
            expr: sympy.Expr = f
        sym: sympy.Symbol = sympy.Symbol(self._symbol)  # создание символьной переменной для интегрирования
        result: sympy.Expr = sympy.integrate(expr, (sym, a, b))  # вычисление определенного интеграла средствами символьной математики
        if result.has(sympy.Integral):  # проверка наличия невычисленного интеграла в результате
            raise ValueError("Не удалось вычислить интеграл аналитически")
        return float(result)

rect_calc: RectangularCalcer = RectangularCalcer(n=100)
simp_calc: SimpsonCalcer = SimpsonCalcer(n=100)
analytic_calc: AnalyticCalcer = AnalyticCalcer.from_config({"symbol": "x"})

print(rect_calc, "|", repr(rect_calc))
print(simp_calc, "|", repr(simp_calc))
print(analytic_calc, "|", repr(analytic_calc))

func_num: Callable[[float], float] = lambda x: x ** 3 + 2 * x  # числовая функция для численных методов
func_sym: str = "x**3 + 2*x"  # строковое представление функции для аналитического метода
lower_bound: float = 0.0
upper_bound: float = 2.0

res_rect: float = rect_calc.calc(func_num, lower_bound, upper_bound)
res_simp: float = simp_calc.calc(func_num, lower_bound, upper_bound)
res_analytic: float = analytic_calc.calc(func_sym, lower_bound, upper_bound)

print(f"\nМетод прямоугольников: {res_rect:.10f} (ошибка: {abs(res_analytic - res_rect):.2e})")
print(f"Метод Симпсона: {res_simp:.10f} (ошибка: {abs(res_analytic - res_simp):.2e})")
print(f"Аналитический результат: {res_analytic:.10f}")

print("\nПроверка работы __slots__:")
try:
    rect_calc.new_attr = 42  # попытка динамического добавления нового атрибута в экземпляр класса
except AttributeError as error:
    print(f"Успешная блокировка нового атрибута: {error}")
