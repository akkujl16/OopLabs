from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any, Protocol
import functools
import json
import time


def log_calls(method: Callable[..., Any]) -> Callable[..., Any]:  # декоратор логирования вызовов и времени работы методов
    @functools.wraps(method)  # копирование имени и документации исходного метода в обертку
    def wrapper(self: Any, *args: Any, **kwargs: Any) -> Any:  # функция-обертка для перехвата вызова метода экземпляра
        print(f"{type(self).__name__}.{method.__name__} начинается")
        start: float = time.perf_counter()
        result: Any = method(self, *args, **kwargs)  # вызов оригинального метода и сохранение результата
        work_time: float = time.perf_counter() - start
        print(f"{type(self).__name__}.{method.__name__} завершён за {work_time:.6f} сек")
        return result
    return wrapper


class Report:  # класс хранения табличных данных отчета
    __slots__ = ("_title", "_columns", "_rows")
    _title: str
    _columns: list[str]
    _rows: list[dict[str, str]]

    def __init__(self, title: str, columns: list[str]) -> None:
        self._title = title
        self._columns = list(columns)
        self._rows = []  # инициализация пустого списка строк отчета

    @property
    def title(self) -> str:  # геттер заголовка отчета
        return self._title

    @property
    def columns(self) -> list[str]:  # геттер списка колонок
        return list(self._columns)

    @property
    def rows_count(self) -> int:  # геттер подсчета количества строк в отчете
        return len(self._rows)

    def add_row(self, row: dict[str, Any]) -> None:  # метод добавления новой строки в отчет
        if set(row.keys()) != set(self._columns):
            raise ValueError("Ключи строки не совпадают с колонками отчёта")
        clean_row: dict[str, str] = {col: str(row[col]) for col in self._columns}  # приведение всех значений строки к строковому типу
        self._rows.append(clean_row)

    def rows(self) -> list[dict[str, str]]:  # метод получения всех строк отчета
        return [dict(r) for r in self._rows]  # возврат списка копий словарей строк

    def __str__(self) -> str:  # метод читаемого строкового представления отчета
        cols_str: str = ", ".join(self._columns)
        return f"Отчёт '{self._title}' ({self.rows_count} строки, колонки: {cols_str})"

    def __repr__(self) -> str:  # метод официального строкового представления для воссоздания объекта
        return f"Report(title={self._title!r}, columns={self._columns!r})"


class IReportExporter(ABC):  # абстрактный базовый класс экспортера отчетов
    __slots__ = ()

    @abstractmethod
    def export(self, report: Report) -> str:  # сигнатура метода преобразования отчета в строку
        ...


class JsonExporter(IReportExporter):  # класс экспортера отчета в формат json
    __slots__ = ()

    @log_calls
    def export(self, report: Report) -> str:  # метод формирования json-строки из отчета
        data: dict[str, Any] = {
            "title": report.title,
            "columns": report.columns,
            "rows": report.rows(),
        }
        return json.dumps(data, ensure_ascii=False, indent=2)  # сериализация словаря в читаемую json-строку


class CsvExporter(IReportExporter):  # класс экспортера отчета в формат csv
    __slots__ = ()

    @log_calls
    def export(self, report: Report) -> str:  # метод формирования csv-строки с разделителем точка с запятой
        lines: list[str] = [";".join(report.columns)]  # заголовки
        for row in report.rows():
            lines.append(";".join(row[col] for col in report.columns))
        return "\n".join(lines)  # склейка всех строк


class MarkdownExporter(IReportExporter):  # класс экспортера отчета в markdown-таблицу
    __slots__ = ()

    @log_calls
    def export(self, report: Report) -> str:  # метод формирования таблицы в разметке markdown
        header: str = "| " + " | ".join(report.columns) + " |"
        sep: str = "| " + " | ".join("---" for _ in report.columns) + " |"  # строки разделителей столбцов
        lines: list[str] = [header, sep]
        for row in report.rows():
            lines.append("| " + " | ".join(row[col] for col in report.columns) + " |")
        return "\n".join(lines)


class Saver(Protocol):  # структурный протокол для объектов сохранения данных
    def save(self, path: str, content: str) -> None:
        ...


class FileSaver:  # класс сохранения содержимого в файл на диске
    __slots__ = ()

    def save(self, path: str, content: str) -> None:  # метод записи текста в файл
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)


class ConsoleSaver:  # класс вывода содержимого в консоль
    __slots__ = ()

    def save(self, path: str, content: str) -> None:  # метод печати содержимого с игнорированием пути
        print(content)


class MemorySaver:  # класс сохранения содержимого в оперативную память
    __slots__ = ("storage",)
    storage: dict[str, str]

    def __init__(self) -> None:
        self.storage = {}

    def save(self, path: str, content: str) -> None:  # метод сохранения текста в словарь по ключу пути
        self.storage[path] = content


class ReportPipeline:  # класс конвейера для экспорта и сохранения отчета
    __slots__ = ("_exporter", "_saver")
    _exporter: IReportExporter
    _saver: Saver

    def __init__(self, exporter: IReportExporter, saver: Saver) -> None:
        self._exporter = exporter
        self._saver = saver

    def run(self, report: Report, path: str) -> None:  # метод запуска процесса экспорта и сохранения
        content: str = self._exporter.export(report)
        self._saver.save(path, content)


report: Report = Report("Продажи", ["date", "product", "amount"])
report.add_row({"date": "2026-12-01", "product": "Ноутбук", "amount": 1200})
report.add_row({"date": "2026-12-02", "product": "Мышь", "amount": 25.5})
report.add_row({"date": "2026-12-03", "product": "Клавиатура", "amount": 80})
report.add_row({"date": "2026-12-04", "product": "Монитор", "amount": 350})

print(report)
print(repr(report))
print("\n")

memory_saver: MemorySaver = MemorySaver()
console_saver: ConsoleSaver = ConsoleSaver()
file_saver: FileSaver = FileSaver()

json_pipeline: ReportPipeline = ReportPipeline(JsonExporter(), memory_saver)
json_pipeline.run(report, "report.json")
print("\nСодержимое из MemorySaver (report.json):")
print(memory_saver.storage["report.json"])
print("\n")

csv_pipeline: ReportPipeline = ReportPipeline(CsvExporter(), console_saver)
print("\nВывод CsvExporter через ConsoleSaver:")
csv_pipeline.run(report, "report.csv")
print("\n")

md_pipeline: ReportPipeline = ReportPipeline(MarkdownExporter(), file_saver)
print("\nЗапуск MarkdownExporter через FileSaver:")
md_pipeline.run(report, "report.md")
print("Файл report.md успешно записан на диск.")
