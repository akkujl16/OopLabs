from dataclasses import dataclass, field, asdict
from typing import Protocol, TypeVar, Sequence, Optional, Type, List, Any
import json
import os

# 1 Создать класс User с атрибутами
@dataclass # 3 Реализовать через dataclass (автоматически создает конструктор, метод сравнения и строковое представление)
class User:
    id: int
    name: str
    login: str
    password: str = field(repr=False) # поле не показывается при строковом представлении класса
    email: Optional[str] = None
    address: Optional[str] = None

# 2 Сделать, чтобы коллекция классов User умела сортироваться по полю name
    def __lt__(self, other: "User"):
        if not isinstance(other, User):
            return NotImplemented
        return self.name.lower() < other.name.lower() # сравнение пользователей по полю name без учета регистра букв

T = TypeVar("T") # универсальная переменная типа T, которая может представлять любой класс

# 4 Создать интерфейс / протокол IDataRepository[T] / DataRepositoryProtocol[T]
class DataRepositoryProtocol(Protocol[T]):
    def get_all(self) -> Sequence[T]:
        ...

    def get_by_id(self, id: int) -> Optional[T]: # старое обозначение T | None
        ...

    def add(self, item: T) -> None:
        ...

    def update(self, item: T) -> None:
        ...

    def delete(self, item: T) -> None:
        ...

# 5 Создать интерфейс / протокол IUserRepository / UserRepositoryProtocol
class UserRepositoryProtocol(DataRepositoryProtocol[User], Protocol):
    def get_by_login(self, login: str) -> Optional[User]:
        ...

# 6. Создать реализацию DataRepository[T]
class DataRepository(DataRepositoryProtocol[T]):
    def __init__(self, filename: str, model_cls: Type[T]) -> None:
        self.filename = filename
        self.model_cls = model_cls
        if not os.path.exists(self.filename):
            self._save_raw([]) # создание пустого файла и запись туда пустого JSON-списка []

    def _load_raw(self) -> List[dict[str, Any]]: # вспомогательный приватный метод для чтения сырых словарей из JSON-файла
        with open(self.filename, "r", encoding="utf-8") as file:
            return json.load(file)

    def _save_raw(self, data: List[dict[str, Any]]) -> None: # вспомогательный приватный метод для сохранения списка словарей в JSON-файл
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4) # запись данных в файл с отступами и поддержкой кириллицы

    def get_all(self) -> Sequence[T]: # метод получения всех записей
        raw_data = self._load_raw()
        result = [] # преобразование каждого словаря обратно в объект класса model_cls с помощью распаковки **item
        for item in raw_data:
            obj = self.model_cls(**item)
            result.append(obj)
        return result

    def get_by_id(self, id: int) -> Optional[T]: # метод поиска записи по id
        for item in self.get_all():
            if getattr(item, "id", None) == id:
                return item
        return None

    def add(self, item: T) -> None: # метод добавления новой записи
        items = list(self.get_all())
        if any(getattr(existing, "id", None) == getattr(item, "id", None) for existing in items): # проверка на объекта с таким же id, чтобы избежать дубликатов
            raise ValueError(f"Объект с id={getattr(item, 'id', None)} уже существует.")
        items.append(item)
        raw_items = []
        for obj in items:
            raw_items.append(asdict(obj)) # dataclass-объект в обычный словарь с помощью asdict() и добавление в raw_items
        self._save_raw(raw_items) # перезапись JSON-файла новым списком словарей

    def update(self, item: T) -> None:
        items = list(self.get_all())
        for index, existing in enumerate(items):
            if getattr(existing, "id", None) == getattr(item, "id", None):
                items[index] = item # старый объект на обновленный
                raw_items = []
                for obj in items:
                    raw_items.append(asdict(obj))
                self._save_raw(raw_items)
                return
        raise ValueError(f"Объект с id={getattr(item, 'id', None)} не найден для обновления")

    def delete(self, item: T) -> None:
        items = list(self.get_all())
        updated_items = [obj for obj in items if getattr(obj, "id", None) != getattr(item, "id", None)] # оставление в списке только тех объектов, чей id не совпадает с удаляемым
        self._save_raw([asdict(obj) for obj in updated_items])

# 7 Создать реализацию UserRepository (наследование функционала от DataRepository[User] и соблюдение контракта UserRepositoryProtocol)
class UserRepository(DataRepository[User], UserRepositoryProtocol):
    def __init__(self, filename: str = "users.json") -> None:
        super().__init__(filename=filename, model_cls=User) # конструктор родительского класса, передача файла и класса

    def get_by_login(self, login: str) -> Optional[User]: # метод поиска пользователя по логину
        for user in self.get_all():
            if user.login == login:
                return user
        return None

# 8 Создать интерфейс / протокол IAuthService / AuthServiceProtocol
class AuthServiceProtocol(Protocol):
    def sign_in(self, user: User) -> None:
        ...

    def sign_out(self, user: User) -> None:
        ...

    @property
    def is_authorized(self) -> bool:
        ...

    @property
    def current_user(self) -> User:
        ...

# 9 Создать реализацию IAuthService / AuthServiceProtocol
class AuthService(AuthServiceProtocol):
    def __init__(self, user_repository: UserRepositoryProtocol, session_file: str = "session.json"): # конструктор для хранения текущей сессии
        self.user_repository = user_repository
        self.session_file = session_file
        self._current_user: Optional[User] = None # приватное поле для хранения текущего пользователя в оперативной памяти
        self._auto_login()

    def _auto_login(self): # приватный метод автоматической авторизации при старте программы
        if os.path.exists(self.session_file):
            with open(self.session_file, "r", encoding="utf-8") as file:
                data = json.load(file) # сохраненные данные сессии
                user_id = data.get("user_id")
                if user_id is not None:
                    user = self.user_repository.get_by_id(user_id) # актуальный профиль пользователя из базы по его id
                    self._current_user = user

    def sign_in(self, user: User): # метод авторизации пользователя
        self._current_user = user
        with open(self.session_file, "w", encoding="utf-8") as file:
            json.dump({"user_id": user.id}, file, ensure_ascii=False, indent=4)

    def sign_out(self, user: User): # метод выхода пользователя из системы
        if self._current_user and self._current_user.id == user.id:
            self._current_user = None # очистка текущего пользователя в памяти
            if os.path.exists(self.session_file):
                os.remove(self.session_file)

    @property
    def is_authorized(self): # свойство проверки статуса авторизации
        return self._current_user is not None

    @property
    def current_user(self) -> Optional[User]: # свойство получения объекта текущего пользователя
        return self._current_user


# 10 Продемонстрировать работу реализованной системы
USERS_FILE = "users.json"
SESSION_FILE = "session.json"

for f in (USERS_FILE, SESSION_FILE): # очистка старых файлов перед началом чистого теста
    if os.path.exists(f):
        os.remove(f)

user_repo = UserRepository(USERS_FILE)
auth_service = AuthService(user_repo, SESSION_FILE)

print("Добавление пользователей")
user1 = User(id=1, name="Иван Петров", login="ivan_p", password="secret_password_1", email="ivan@example.com")
user2 = User(id=2, name="Анна Смирнова", login="anna_s", password="my_password_2", address="г. Москва")
user3 = User(id=3, name="Борис Иванов", login="boris_i", password="12345_password")

user_repo.add(user1)
user_repo.add(user2)
user_repo.add(user3)

print("Список пользователей в базе:")
for u in user_repo.get_all():
    print(" ", u)

print("\n Проверка сортировки по полю name")
sorted_users = sorted(user_repo.get_all())
for u in sorted_users:
    print(" ", u)

print("\n Редактирование свойств пользователя")
found_user = user_repo.get_by_login("ivan_p")
if found_user:
    found_user.address = "г. Санкт-Петербург"
    found_user.name = "Иван Сергеевич Петров"
    user_repo.update(found_user)
    print("Обновленный пользователь: ", user_repo.get_by_id(1))

print("\n Авторизация пользователя")
print("Авторизован ли кто-то сейчас", auth_service.is_authorized)
auth_service.sign_in(user1)
print("Авторизован после sign_in ", auth_service.is_authorized)
print("Текущий пользователь:", auth_service.current_user)

print("\n Смена текущего пользователя")
auth_service.sign_out(user1)
print("После выхода (sign_out), текущий пользователь:", auth_service.current_user)
auth_service.sign_in(user2)
print("Вошел новый пользователь:", auth_service.current_user)

print("\n Автоматическая авторизация при повторном заходе в программу")
new_user_repo = UserRepository(USERS_FILE)
new_auth_service = AuthService(new_user_repo, SESSION_FILE)
print("Статус авторизации после перезапуска:", new_auth_service.is_authorized)
print("Автоматически авторизованный пользователь:", new_auth_service.current_user)
