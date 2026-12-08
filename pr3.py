import math
from typing import Iterator, Union  # импорт Iterator и Union для создания аннотаций типов

class Point3d:
    _total_points_count: int = 0  # аннотация целочисленного типа атрибута класса

    def __init__(self, x: float, y: float, z: float) -> None:  # аннотация вещественных параметров и отсутствия возвращаемого значения
        self.x: float = float(x)  # аннотация вещественного типа поля объекта
        self.y: float = float(y)  # аннотация вещественного типа поля объекта
        self.z: float = float(z)  # аннотация вещественного типа поля объекта
        Point3d._total_points_count += 1

    def __str__(self) -> str:  # аннотация строкового возвращаемого значения
        return f"({self.x:.2f}, {self.y:.2f}, {self.z:.2f})"

    def __repr__(self) -> str:  # аннотация строкового возвращаемого значения
        return f"Point3d(x={self.x:.2f}, y={self.y:.2f}, z={self.z:.2f})"

    def distance_to(self, other: "Point3d") -> float:  # аннотация параметра текущего класса и вещественного возврата
        return math.hypot(other.x - self.x, other.y - self.y, other.z - self.z)

    @classmethod
    def origin(cls) -> "Point3d":  # аннотация возврата экземпляра текущего класса
        return cls(0.0, 0.0, 0.0)

    @classmethod
    def clone(cls, point: "Point3d") -> "Point3d":  # аннотация параметра и возврата экземпляра текущего класса
        return cls(point.x, point.y, point.z)

    @classmethod
    def from_spherical(cls, r: float, theta_degrees: float, phi_degrees: float) -> "Point3d":  # аннотация вещественных параметров и возврата точки
        theta = math.radians(theta_degrees)
        phi = math.radians(phi_degrees)
        x = r * math.sin(theta) * math.cos(phi)
        y = r * math.sin(theta) * math.sin(phi)
        z = r * math.cos(theta)
        return cls(x, y, z)

    @staticmethod
    def distance_between(p1: tuple[float, float, float], p2: tuple[float, float, float]) -> float:  # аннотация кортежей из трех вещественных чисел и вещественного возврата
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2])

Number = Union[int, float]  # определение псевдонима типа для целого или вещественного числа

class Vector3d:
    def __init__(self, x: float, y: float, z: float) -> None:  # аннотация вещественных параметров и отсутствия возвращаемого значения
        self.x: float = float(x)  # аннотация вещественного типа поля объекта
        self.y: float = float(y)  # аннотация вещественного типа поля объекта
        self.z: float = float(z)  # аннотация вещественного типа поля объекта

    def __str__(self) -> str:  # аннотация строкового возвращаемого значения
        return f"({self.x:.2f}, {self.y:.2f}, {self.z:.2f})"

    def __repr__(self) -> str:  # аннотация строкового возвращаемого значения
        return f"Vector3d(x={self.x:.2f}, y={self.y:.2f}, z={self.z:.2f})"

    @classmethod
    def from_points(cls, start: Point3d, end: Point3d) -> "Vector3d":  # аннотация параметров класса Point3d и возврата вектора
        return cls(end.x - start.x, end.y - start.y, end.z - start.z)

    def _magnitude(self) -> float:  # аннотация вещественного возвращаемого значения
        return math.hypot(self.x, self.y, self.z)

    def __eq__(self, other: object) -> bool:  # аннотация параметра любого базового типа и логического возврата
        if not isinstance(other, Vector3d):
            return NotImplemented
        if math.isclose(self.x, other.x) and math.isclose(self.y, other.y) and math.isclose(self.z, other.z):
            return True
        else:
            return False

    def __gt__(self, other: "Vector3d") -> bool:  # аннотация параметра вектора и логического возврата
        if not isinstance(other, Vector3d):
            return NotImplemented
        return self._magnitude() > other._magnitude()

    def __lt__(self, other: "Vector3d") -> bool:  # аннотация параметра вектора и логического возврата
        if not isinstance(other, Vector3d):
            return NotImplemented
        return self._magnitude() < other._magnitude()

    def _extract_components(self, other: Union["Vector3d", Number]) -> tuple[float, float, float]:  # аннотация объединенного типа параметра и возврата кортежа из трех чисел
        if isinstance(other, Vector3d):
            return other.x, other.y, other.z
        if isinstance(other, (int, float)):
            val = float(other)
            return val, val, val
        raise TypeError("Операнд должен быть Vector3d или числом")

    def __add__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # аннотация параметра вектора или числа и возврата вектора
        ox, oy, oz = self._extract_components(other)
        return Vector3d(self.x + ox, self.y + oy, self.z + oz)

    def __radd__(self, other: Number) -> "Vector3d":  # аннотация числового параметра и возврата вектора
        return self.__add__(other)

    def __sub__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # аннотация параметра вектора или числа и возврата вектора
        ox, oy, oz = self._extract_components(other)
        return Vector3d(self.x - ox, self.y - oy, self.z - oz)

    def __rsub__(self, other: Number) -> "Vector3d":  # аннотация числового параметра и возврата вектора
        ox, oy, oz = self._extract_components(other)
        return Vector3d(ox - self.x, oy - self.y, oz - self.z)

    def __mul__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # аннотация параметра вектора или числа и возврата вектора
        ox, oy, oz = self._extract_components(other)
        return Vector3d(self.x * ox, self.y * oy, self.z * oz)

    def __rmul__(self, other: Number) -> "Vector3d":  # аннотация числового параметра и возврата вектора
        return self.__mul__(other)

    def __truediv__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # аннотация параметра вектора или числа и возврата вектора
        ox, oy, oz = self._extract_components(other)
        return Vector3d(self.x / ox, self.y / oy, self.z / oz)

    def __rtruediv__(self, other: Number) -> "Vector3d":  # аннотация числового параметра и возврата вектора
        ox, oy, oz = self._extract_components(other)
        return Vector3d(ox / self.x, oy / self.y, oz / self.z)

    def __iadd__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # аннотация параметра вектора или числа и возврата вектора
        ox, oy, oz = self._extract_components(other)
        self.x += ox
        self.y += oy
        self.z += oz
        return self

    def __isub__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # аннотация параметра вектора или числа и возврата вектора
        ox, oy, oz = self._extract_components(other)
        self.x -= ox
        self.y -= oy
        self.z -= oz
        return self

    def __imul__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # аннотация параметра вектора или числа и возврата вектора
        ox, oy, oz = self._extract_components(other)
        self.x *= ox
        self.y *= oy
        self.z *= oz
        return self

    def __itruediv__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # аннотация параметра вектора или числа и возврата вектора
        ox, oy, oz = self._extract_components(other)
        self.x /= ox
        self.y /= oy
        self.z /= oz
        return self

    def __matmul__(self, other: "Vector3d") -> "Vector3d":  # аннотация параметра вектора и возврата вектора
        if not isinstance(other, Vector3d):
            raise TypeError("Векторное произведение возможно только между объектами Vector3d")
        cx = self.y * other.z - self.z * other.y
        cy = self.z * other.x - self.x * other.z
        cz = self.x * other.y - self.y * other.x
        return Vector3d(cx, cy, cz)

    @staticmethod
    def is_collinear(a: "Vector3d", b: "Vector3d", c: "Vector3d") -> bool:  # аннотация трех параметров векторов и логического возврата
        zero = Vector3d(0.0, 0.0, 0.0)
        return (a @ b) == zero and (b @ c) == zero and (a @ c) == zero

    @staticmethod
    def is_complanar(a: "Vector3d", b: "Vector3d", c: "Vector3d") -> bool:  # аннотация трех параметров векторов и логического возврата
        cross_bc = b @ c
        scalar_triple = a.x * cross_bc.x + a.y * cross_bc.y + a.z * cross_bc.z
        return round(scalar_triple, 6) == 0

    def __len__(self) -> int:  # аннотация целочисленного возвращаемого значения
        return int(round(self._magnitude()))

    def __getitem__(self, key: Union[int, str]) -> float:  # аннотация ключа как целого числа или строки и вещественного возврата
        if key == 0 or key == "x":
            return self.x
        if key == 1 or key == "y":
            return self.y
        if key == 2 or key == "z":
            return self.z
        raise KeyError(f"Недопустимый ключ или индекс компоненты: {key}")

    def __iter__(self) -> Iterator[float]:  # аннотация возврата итератора вещественных чисел
        return iter((self.x, self.y, self.z))
