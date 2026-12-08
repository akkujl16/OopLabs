import math

class Point2D:  # класса точки на двумерной плоскости
    _total_points_count: int = 0

    def __init__(self, x: float, y: float) -> None:
        self.x: float = float(x)
        self.y: float = float(y)
        Point2D._total_points_count += 1

    def __str__(self) -> str:  # маг метод для пользовательского строкового вывода
        return f"({self.x:.2f}, {self.y:.2f})"

    def __repr__(self) -> str:  # маг метод для отладочного строкового вывода
        return f"Point2D(x={self.x:.2f}, y={self.y:.2f})"

    def distance_to(self, other: "Point2D") -> float:  # метода расчет расстояния до другой точки
        return math.hypot(other.x - self.x, other.y - self.y)

    @classmethod
    def origin(cls) -> "Point2D":  # фабричный метод для создания точки в начале координат
        return cls(0.0, 0.0)

    @classmethod
    def clone(cls, point: "Point2D") -> "Point2D":  # фабричный метод для клонирования точки
        return cls(point.x, point.y)

    @classmethod
    def from_polar(cls, r: float, theta_degrees: float) -> "Point2D":  # фабричный метод для полярных координат
        theta_radians = math.radians(theta_degrees)
        x = r * math.cos(theta_radians)
        y = r * math.sin(theta_radians)
        return cls(x, y)

    @staticmethod
    def distance_between(p1: tuple[float, float], p2: tuple[float, float]) -> float:  # статический метод для расстояния между двумя кортежами
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

p1 = Point2D(3.14, 2.7)
p2 = Point2D(6.0, 6.0)
print(f"Точка p1 (str): {p1}")
print(f"Точка p1 (repr): {repr(p1)}")

print(f"Расстояние от p1 до p2: {p1.distance_to(p2):.2f}")

p_origin = Point2D.origin()  # точка в начале координат
print(f"Начало координат: {p_origin}")

p_clone = Point2D.clone(p1)
print(f"Клон точки p1: {repr(p_clone)}")

p_polar = Point2D.from_polar(10, 60)
print(f"Из полярных координат: {p_polar}")

dist_tuples = Point2D.distance_between((0, 0), (3, 4))
print(f"Расстояние между кортежами: {dist_tuples}")

print(f"Всего создано объектов Point2D: {Point2D._total_points_count}")
