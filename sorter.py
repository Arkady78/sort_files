import os
import sys
from typing import Generator

SORT_RULE = {
    (".jpeg", ".png", ".jpg", ".svg"): "Images",
    (".doc", ".docx", ".txt", ".pdf", ".xlsx", ".pptx"): "Documents",
    (".zip", ".gz", ".tar"): "Archives",
    (".mp3", ".ogg", ".wav", ".amr"): "Audio",
    (".avi", ".mp4", ".mov", ".mkv"): "Video"
}


def get_folder() -> str:
    """
    Функция проверяет:
    - наличие аргумента командной строки,
    - что аргумент - валидный путь к папке.
    При отсутствии ошибок возвращает путь к проверяемой папке, полученный из аргумента командной строки
    """
    args = sys.argv
    if len(args) != 2:
        sys.stderr.write("Ошибка: В качестве аргумента в командной строке должен быть указан путь к папке.\n")
        sys.exit(1)
    if not (os.path.exists(args[1]) and os.path.isdir(args[1])):
        sys.stderr.write("Ошибка: Путь в параметре не существует или не является папкой.\n")
        sys.exit(1)
    return args[1]


def get_files_from_folder(folder: str) -> Generator[str]:
    """
    Функция-генератор выполняет рекурсивный обход папок и файлов в заданной папке.
    Возвращает по запросу найденные имена файлов в папке и во всех вложенных подпапках.

    """
    for root, _, filenames in os.walk(folder):
        for filename in filenames:
            yield os.path.join(root, filename)


def remove_empty_dirs(folder: str) -> None:
    """
    Функция удаляет все пустые папки, оставшиеся после переноса файлов.
    """
    for root, foldernames, _ in os.walk(folder, topdown=False):
        for foldername in foldernames:
            path = os.path.join(root, foldername)
            try:
                os.rmdir(path)
                print(f"Удалена пустая папка: {path}")
            except OSError:
                pass


if __name__ == '__main__':
    # Получаем имя проверяемой папки
    WORK_DIR = get_folder()

    # Из функции-генератора получаем имена фйлов и в зависимости от расширения разносим файлы по соответствующим папкам,
    # которые создаются в процессе переноса (если еще не были созданы).
    for file in get_files_from_folder(WORK_DIR):
        ext = os.path.splitext(file)[1].lower()
        filename = os.path.basename(file)
        for exts, folder_name in SORT_RULE.items():
            if ext in exts:
                os.makedirs(os.path.join(WORK_DIR, folder_name), exist_ok=True)
                os.rename(file, os.path.join(WORK_DIR, folder_name, filename))
                sys.stdout.write(f"Файл {file} перенесен в папку {os.path.join(WORK_DIR, folder_name)}\n")
                break
        else:
            os.makedirs(os.path.join(WORK_DIR, 'Other'), exist_ok=True)
            os.rename(file, os.path.join(WORK_DIR, 'Other', filename))
            sys.stdout.write(f"Файл {file} перенесен в папку {os.path.join(WORK_DIR, 'Other')}\n")

    # Удаление пустых папок, оставшихся после переноса файлов
    remove_empty_dirs(WORK_DIR)
