import math
from typing import Iterator, Union

class Point3d:
    _total_points_count: int = 0

    def __init__(self, x: float, y: float, z: float) -> None:
        self.x: float = float(x)
        self.y: float = float(y)
        self.z: float = float(z)
        Point3d._total_points_count += 1

    def __str__(self) -> str:
        return f"({self.x:.2f}, {self.y:.2f}, {self.z:.2f})"

    def __repr__(self) -> str:
        return f"Point3d(x={self.x:.2f}, y={self.y:.2f}, z={self.z:.2f})"

    def distance_to(self, other: "Point3d") -> float:
        return math.hypot(other.x - self.x, other.y - self.y, other.z - self.z)

    @classmethod
    def origin(cls) -> "Point3d":
        return cls(0.0, 0.0, 0.0)

    @classmethod
    def clone(cls, point: "Point3d") -> "Point3d":
        return cls(point.x, point.y, point.z)

    @classmethod
    def from_spherical(cls, r: float, theta_degrees: float, phi_degrees: float) -> "Point3d":
        theta = math.radians(theta_degrees)
        phi = math.radians(phi_degrees)
        x = r * math.sin(theta) * math.cos(phi)
        y = r * math.sin(theta) * math.sin(phi)
        z = r * math.cos(theta)
        return cls(x, y, z)

    @staticmethod
    def distance_between(p1: tuple[float, float, float], p2: tuple[float, float, float]) -> float:
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2])

Number = Union[int, float]

class Vector3d:  # класс трехмерного вектора
    def __init__(self, x: float, y: float, z: float) -> None:
        self.x: float = float(x)
        self.y: float = float(y)
        self.z: float = float(z)

    def __str__(self) -> str:  # маг метод пользовательского строкового представления
        return f"({self.x:.2f}, {self.y:.2f}, {self.z:.2f})"

    def __repr__(self) -> str:  # маг метод отладочного строкового представления
        return f"Vector3d(x={self.x:.2f}, y={self.y:.2f}, z={self.z:.2f})"

    @classmethod
    def from_points(cls, start: Point3d, end: Point3d) -> "Vector3d":  # фабричный метод создания вектора по двум точкам
        return cls(end.x - start.x, end.y - start.y, end.z - start.z)

    def _magnitude(self) -> float:  # вспомогательный метод вычисления длины/модуля вектора
        return math.hypot(self.x, self.y, self.z)

    def __eq__(self, other: object) -> bool:  # маг метод проверки равенства векторов
        if not isinstance(other, Vector3d):
            return NotImplemented
        if math.isclose(self.x, other.x) and math.isclose(self.y, other.y) and math.isclose(self.z, other.z):
            return True
        else:
            return False

    def __gt__(self, other: "Vector3d") -> bool:  # маг метод сравнения больше
        if not isinstance(other, Vector3d):
            return NotImplemented
        return self._magnitude() > other._magnitude()

    def __lt__(self, other: "Vector3d") -> bool:  # маг метод сравнения меньше
        if not isinstance(other, Vector3d):
            return NotImplemented
        return self._magnitude() < other._magnitude()

    def _extract_components(self, other: Union["Vector3d", Number]) -> tuple[float, float, float]:  # метод извлечения компонентов операнда
        if isinstance(other, Vector3d):  # другой вектор в качестве операнда
            return other.x, other.y, other.z
        if isinstance(other, (int, float)):  # число в качестве операнда
            val = float(other)
            return val, val, val
        raise TypeError("Операнд должен быть Vector3d или числом")

    def __add__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # маг метод сложения справа
        ox, oy, oz = self._extract_components(other)  # получение компонентов второго операнда
        return Vector3d(self.x + ox, self.y + oy, self.z + oz)

    def __radd__(self, other: Number) -> "Vector3d":  # маг метод сложения слева
        return self.__add__(other)

    def __sub__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # маг метод вычитания справа
        ox, oy, oz = self._extract_components(other)
        return Vector3d(self.x - ox, self.y - oy, self.z - oz)

    def __rsub__(self, other: Number) -> "Vector3d":  # маг метод вычитания слева
        ox, oy, oz = self._extract_components(other)
        return Vector3d(ox - self.x, oy - self.y, oz - self.z)

    def __mul__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # маг метод умножения справа
        ox, oy, oz = self._extract_components(other)
        return Vector3d(self.x * ox, self.y * oy, self.z * oz)

    def __rmul__(self, other: Number) -> "Vector3d":  # маг метод умножения слева
        return self.__mul__(other)

    def __truediv__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # маг метод деления справа
        ox, oy, oz = self._extract_components(other)
        return Vector3d(self.x / ox, self.y / oy, self.z / oz)

    def __rtruediv__(self, other: Number) -> "Vector3d":  # маг метод деления слева
        ox, oy, oz = self._extract_components(other)
        return Vector3d(ox / self.x, oy / self.y, oz / self.z)

    def __iadd__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # метод инкрементального сложения
        ox, oy, oz = self._extract_components(other)
        self.x += ox
        self.y += oy
        self.z += oz
        return self

    def __isub__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # метод инкрементального вычитания
        ox, oy, oz = self._extract_components(other)
        self.x -= ox
        self.y -= oy
        self.z -= oz
        return self

    def __imul__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # метод инкрементального умножения
        ox, oy, oz = self._extract_components(other)
        self.x *= ox
        self.y *= oy
        self.z *= oz
        return self

    def __itruediv__(self, other: Union["Vector3d", Number]) -> "Vector3d":  # метод инкрементального деления
        ox, oy, oz = self._extract_components(other)
        self.x /= ox
        self.y /= oy
        self.z /= oz
        return self

    def __matmul__(self, other: "Vector3d") -> "Vector3d":  # метод векторного произведения
        if not isinstance(other, Vector3d):
            raise TypeError("Векторное произведение возможно только между объектами Vector3d")
        cx = self.y * other.z - self.z * other.y
        cy = self.z * other.x - self.x * other.z
        cz = self.x * other.y - self.y * other.x
        return Vector3d(cx, cy, cz)

    @staticmethod
    def is_collinear(a: "Vector3d", b: "Vector3d", c: "Vector3d") -> bool:  # метод проверки коллинеарности трех векторов
        zero = Vector3d(0.0, 0.0, 0.0)
        return (a @ b) == zero and (b @ c) == zero and (a @ c) == zero

    @staticmethod
    def is_complanar(a: "Vector3d", b: "Vector3d", c: "Vector3d") -> bool:  # метод проверки компланарности трех векторов
        cross_bc = b @ c  # вычисление векторного произведения второго и третьего векторов
        scalar_triple = a.x * cross_bc.x + a.y * cross_bc.y + a.z * cross_bc.z  # вычисление смешанного произведения трех векторов
        return round(scalar_triple, 6) == 0

    def __len__(self) -> int:  # маг метод определения длины объекта
        return int(round(self._magnitude()))

    def __getitem__(self, key: Union[int, str]) -> float: # маг метод доступа по индексу или ключу
        if key == 0 or key == "x":
            return self.x
        if key == 1 or key == "y":
            return self.y
        if key == 2 or key == "z":
            return self.z
        raise KeyError(f"Недопустимый ключ или индекс компоненты: {key}")

    def __iter__(self) -> Iterator[float]: # маг метод итерации по компонентам вектора
        return iter((self.x, self.y, self.z))


# --- Демонстрация работоспособности ---
print("Демонстрация Point3d")
p1 = Point3d(1.0, 2.0, 3.0)
p2 = Point3d(4.0, 6.0, 3.0)
print(f"p1 (str): {p1}, p2 (repr): {repr(p2)}")
print(f"Расстояние между p1 и p2: {p1.distance_to(p2):.2f}")
print(f"Начало координат: {Point3d.origin()}")
print(f"Клон p1: {Point3d.clone(p1)}")
print(f"Из сферических координат: {Point3d.from_spherical(10, 90, 0)}")
print(f"Расстояние между кортежами: {Point3d.distance_between((0, 0, 0), (1, 2, 2))}")
print(f"Всего создано точек Point3d: {Point3d._total_points_count}\n")

print("Создание Vector3d, вывод и фабричный метод")
v1 = Vector3d(3, 4, 5)
v2 = Vector3d.from_points(p1, p2)
print(f"v1 (str): {v1}")
print(f"v1 (repr): {repr(v1)}")
print(f"v2 из точек p1 -> p2: {v2}\n")

print("Операции сравнения")
v3 = Vector3d(3.0, 4.0, 5.0)
print(f"v1 == v3: {v1 == v3}")
print(f"v1 > v2 (по длине): {v1 > v2}")
print(f"v2 < v1 (по длине): {v2 < v1}\n")

print("Арифметика (справа и слева)")
print(f"v1 + 3 = {v1 + 3}")
print(f"3 + v1 = {3 + v1}")
print(f"10 - v1 = {10 - v1}")
print(f"v1 * v2 = {v1 * v2}")
print(f"12 / v2 = {12 / Vector3d(2, 3, 4)}\n")

print("Инкрементальные операции")
old_id = id(v1)
v1 += 2
v1 *= 2
v1 -= 2
v1 /= 2
print(f"v1 после +=, *=, -=, /= : {v1} (ID объекта: {id(v1) == old_id})\n")

print("Векторное произведение")
i_vec = Vector3d(1, 0, 0)
j_vec = Vector3d(0, 1, 0)
print(f"i @ j = {i_vec @ j_vec}\n")

print("Коллинеарность и компланарность")
c1 = Vector3d(1, 2, 3)
c2 = Vector3d(2, 4, 6)
c3 = Vector3d(-3, -6, -9)
print(f"c1, c2, c3 коллинеарны: {Vector3d.is_collinear(c1, c2, c3)}")
print(f"i, j, (i + j) компланарны: {Vector3d.is_complanar(i_vec, j_vec, i_vec + j_vec)}")
print(f"i, j, k компланарны: {Vector3d.is_complanar(i_vec, j_vec, Vector3d(0, 0, 1))}\n")

print("Длина вектора, индексация и цикл for")
v_test = Vector3d(3, 4, 12)
print(f"Длина: {len(v_test)}")
print(f"Доступ по индексу v_test[0]: {v_test[0]}, по имени v_test['z']: {v_test['z']}")
print("Перебор компонентов через for:", [comp for comp in v_test])
