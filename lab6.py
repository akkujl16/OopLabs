import json
import sys
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Type

# Часть 4 логирования событий одновременно в консоль и в текстовый файл
class EventLogger:
    def __init__(self, log_filepath: str = "keyboard_log.txt"):
        self.log_filepath = log_filepath
        self.text_buffer = ""  # строка-буфер для хранения набранного текста
        with open(self.log_filepath, "w", encoding="utf-8") as f:
            f.write("Начало новой сессии виртуальной клавиатуры\n")

    def log_input(self, action_name: str):  # метод для вывода нажатой клавиши или действия в консоль
        print(action_name)

    def write_to_file(self, message: str, is_char: bool = False, is_delete: bool = False):  # метод для обновления состояния текста и записи результата в файл
        if is_char:
            self.text_buffer += message
            output = self.text_buffer
        elif is_delete:
            self.text_buffer = self.text_buffer[:-1]
            output = self.text_buffer
        else:
            output = message

        with open(self.log_filepath, "a", encoding="utf-8") as f:
            f.write(f"{output}\n")

# Часть 1 паттерн Command
class Command(ABC):  # абстрактный базовый класс команды, который не зависит от класса клавиатуры
    @abstractmethod
    def execute(self, logger: EventLogger) -> None:
        pass
    @abstractmethod
    def undo(self, logger: EventLogger) -> None:
        pass

class TypeCharCommand(Command):  # класс команды для ввода одного символа
    def __init__(self, char: str):
        self.char = char
        self.last_executed: Optional[str] = None  # временное поле для времени запуска

    def execute(self, logger: EventLogger) -> None:  # метод выполнения печати символа
        self.last_executed = datetime.now().isoformat()
        logger.write_to_file(self.char, is_char=True)

    def undo(self, logger: EventLogger) -> None:  # метод отмены печати символа
        sys.stdout.write("\b \b")  # стирание последней буквы
        sys.stdout.flush()  # очистка буфера вывода
        logger.write_to_file("", is_delete=True)

class VolumeUpCommand(Command):  # класс команды для увеличения громкости
    def execute(self, logger: EventLogger) -> None:
        msg = "volume increased +20%"
        logger.write_to_file(msg)

    def undo(self, logger: EventLogger) -> None:
        msg = "volume decreased -20%"
        logger.write_to_file(msg)

class VolumeDownCommand(Command):  # класс команды для уменьшения громкости
    def execute(self, logger: EventLogger) -> None:
        msg = "volume decreased -20%"
        logger.write_to_file(msg)

    def undo(self, logger: EventLogger) -> None:
        msg = "volume increased +20%"
        logger.write_to_file(msg)

class MediaPlayerCommand(Command):  # класс команды для запуска и закрытия медиаплеера
    def execute(self, logger: EventLogger) -> None:
        msg = "media player launched"
        logger.write_to_file(msg)

    def undo(self, logger: EventLogger) -> None:
        msg = "media player closed"
        logger.write_to_file(msg)

# Часть 2 виртуальная клавиатура
class Keyboard:  # класс виртуальной клавиатуры
    def __init__(self, logger: EventLogger):
        self._logger = logger
        self._bindings: Dict[str, Command] = {}  # пустой словарь привязок клавиш к командам
        self._undo_stack: List[Command] = []  # пустой стек выполненных команд для отмены
        self._redo_stack: List[Command] = []  # пустой стек отмененных команд для повтора

    def bind_key(self, key_combo: str, command: Command) -> None:  # метод привязки комбинации клавиш к команде
        self._bindings[key_combo] = command

    def get_bindings(self) -> Dict[str, Command]:  # метод получения текущих привязок клавиш
        return dict(self._bindings)

    def set_bindings(self, bindings: Dict[str, Command]) -> None:  # метод установки новых привязок клавиш
        self._bindings = dict(bindings)
        self.clear_history()

    def clear_history(self) -> None:  # метод полной очистки истории действий
        self._undo_stack.clear()
        self._redo_stack.clear()

    def press_key(self, key_combo: str) -> None:  # метод обработки нажатия клавиши или комбинации
        command = self._bindings.get(key_combo)  # поиск привязанной команды в словаре
        if not command:
            print(f"Комбинация '{key_combo}' не назначена.")
            return
        if isinstance(command, TypeCharCommand):  # проверка принадлежности команды к вводу символа
            self._logger.log_input(command.char)
        else:
            self._logger.log_input(key_combo)

        command.execute(self._logger)
        self._undo_stack.append(command)
        self._redo_stack.clear()

    def undo(self) -> None:  # метод отмены последнего выполненного действия
        if not self._undo_stack:
            print("Нечего отменять.")
            return

        self._logger.log_input("undo")
        command = self._undo_stack.pop()
        command.undo(self._logger)
        self._redo_stack.append(command)

    def redo(self) -> None:  # метод повтора последнего отмененного действия
        if not self._redo_stack:
            print("Нечего повторять.")
            return

        self._logger.log_input("redo")
        command = self._redo_stack.pop()
        command.execute(self._logger)
        self._undo_stack.append(command)

# Часть 3 сохранение состояния
class IFileStorage(ABC):  # абстрактный интерфейс хранилища файлов
    @abstractmethod
    def save(self, data: dict, filepath: str) -> None:  # объявление метода сохранения словаря в файл
        pass
    @abstractmethod
    def load(self, filepath: str) -> dict:  # объявление метода чтения словаря из файла
        pass

class JsonStorage(IFileStorage):  # реализация хранилища в формате json
    def save(self, data: dict, filepath: str) -> None:  # метод сохранения данных в json-файл
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)  # запись словаря в json-файл с отступами

    def load(self, filepath: str) -> dict:  # метод загрузки данных из json-файла
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

class TextStorage(IFileStorage):  # реализация хранилища в текстовом формате
    def save(self, data: dict, filepath: str) -> None:  # метод сохранения данных в текстовый файл
        with open(filepath, "w", encoding="utf-8") as f:
            for key, cmd_info in data.items():  # перебор пар клавиша-параметры в словаре
                param_str = json.dumps(cmd_info, ensure_ascii=False)  # преобразование параметров команды в строку
                f.write(f"{key} => {param_str}\n")

    def load(self, filepath: str) -> dict:  # метод загрузки данных из текстового файла
        result = {}
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                key, param_str = line.split(" => ", 1)
                result[key] = json.loads(param_str)  # преобразование строки параметров обратно в словарь
        return result

class CommandSerializer:  # класс сериализации и фабрики команд
    _command_registry: Dict[str, Type[Command]] = {  # словарь-реестр соответствия имен и классов команд
        "TypeCharCommand": TypeCharCommand,
        "VolumeUpCommand": VolumeUpCommand,
        "VolumeDownCommand": VolumeDownCommand,
        "MediaPlayerCommand": MediaPlayerCommand,
    }

    @classmethod
    def to_dict(cls, command: Command) -> dict:  # метод преобразования объекта команды в словарь
        cmd_type = command.__class__.__name__  # получение строкового имени класса команды
        data = {"type": cmd_type}
        if isinstance(command, TypeCharCommand):
            data["symbol"] = command.char
        return data

    @classmethod
    def from_dict(cls, data: dict) -> Command:  # фабричный метод создания команды из словаря
        cmd_type = data.get("type")
        command_class = cls._command_registry.get(cmd_type)  # поиск класса команды в реестре
        if not command_class:
            raise ValueError(f"Неизвестный тип команды при загрузке: {cmd_type}")
        if command_class is TypeCharCommand:
            return TypeCharCommand(char=data["symbol"])
        return command_class()  # создание экземпляра для команд без параметров

class KeyboardStateSaver:  # класс для сохранения и загрузки состояния клавиатуры
    def __init__(self, storage: IFileStorage):
        self._storage = storage

    def save_state(self, keyboard: Keyboard, filepath: str) -> None:  # метод сохранения настроек клавиатуры
        bindings = keyboard.get_bindings()
        serialized_data = {  # начало генератора словаря сериализованных команд
            key_combo: CommandSerializer.to_dict(cmd)  # преобразование каждой команды в словарь
            for key_combo, cmd in bindings.items()  # перебор всех привязок клавиатуры
        }
        self._storage.save(serialized_data, filepath)  # передача словаря в хранилище для записи

    def load_state(self, keyboard: Keyboard, filepath: str) -> None:  # метод загрузки настроек в клавиатуру
        raw_data = self._storage.load(filepath)
        restored_bindings = {  # начало генератора словаря восстановленных команд
            key_combo: CommandSerializer.from_dict(cmd_data)  # создание объекта команды из словаря через фабрику
            for key_combo, cmd_data in raw_data.items()  # перебор всех записей из загруженных данных
        }
        keyboard.set_bindings(restored_bindings)  # установка восстановленных привязок в клавиатуру

# Часть 5 демонстрация
log_file = "keyboard_log.txt"
json_config = "keymap.json"
txt_config = "keymap.txt"

logger = EventLogger(log_file)
kb = Keyboard(logger)  # объект виртуальной клавиатуры

print(" Настройка привязок клавиш ")
kb.bind_key("a", TypeCharCommand("a"))
kb.bind_key("b", TypeCharCommand("b"))
kb.bind_key("c", TypeCharCommand("c"))
kb.bind_key("d", TypeCharCommand("d"))
kb.bind_key("ctrl++", VolumeUpCommand())
kb.bind_key("ctrl+-", VolumeDownCommand())
kb.bind_key("ctrl+p", MediaPlayerCommand())

kb.bind_key("d", VolumeUpCommand())
kb.bind_key("d", TypeCharCommand("d"))  # возврат клавише d команды ввода символа d

print(" Выполнение команд, Undo и Redo ")
kb.press_key("a")
kb.press_key("b")
kb.press_key("c")
kb.undo()  # вызов отмены последнего действия (удаление c)
kb.undo()  # вызов отмены предыдущего действия (удаление b)
kb.redo()  # вызов повтора отмененного действия (возврат b)
kb.press_key("ctrl++")
kb.press_key("ctrl+-")
kb.press_key("ctrl+p")
kb.press_key("d")
kb.undo()  # вызов отмены последнего действия (удаление d)
kb.undo()  # вызов отмены предыдущего действия (закрытие плеера)

print("\n Сохранение в JSON ")
json_saver = KeyboardStateSaver(JsonStorage())
json_saver.save_state(kb, json_config)  # сохранение текущих привязок клавиатуры в json-файл

with open(json_config, "r", encoding="utf-8") as f:
    print(f"Содержимое {json_config} (поле 'char' -> 'symbol', 'last_executed' пропущено): ")
    print(f.read())

print(" Проверка независимости от формата: сохранение и загрузка через TextStorage ")
txt_saver = KeyboardStateSaver(TextStorage())  # создание сохранятеля с текстовым хранилищем
txt_saver.save_state(kb, txt_config)  # сохранение привязок клавиатуры в текстовый файл

new_kb = Keyboard(logger)
txt_saver.load_state(new_kb, txt_config)  # загрузка привязок из текстового файла в новую клавиатуру

print(" Проверка работы восстановленной клавиатуры: ")
new_kb.press_key("a")
new_kb.press_key("ctrl+p")

print(f"\n Содержимое итогового файла логов ({log_file})")
with open(log_file, "r", encoding="utf-8") as f:
    print(f.read())
