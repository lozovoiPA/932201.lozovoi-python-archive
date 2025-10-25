from compression import zstd
from compression import bz2

import tarfile
import io

import os
import argparse

from timeit import default_timer as timer

def print_benchmark(time, text):
    cutoff = 0.01
    if(time < cutoff):
        text += f'<{cutoff}с'
    else:
        text += f'{time:.2f}с'
    print(text)
def get_benchmark(func, *args):
    start = timer()
    func(*args)
    end = timer()
    delta = end - start
    return delta

def tar_decompress(dst, filename, compression):
    with tarfile.open(filename, compression) as tar:
        tar.extractall(dst, filter='data')
def tar_compress(src, filename, compression):
    with tarfile.open(filename, compression) as tar:
        for s in src:
            tar.add(s, s.split('\\')[-1]) # Сохраняем в архиве только сам файл/папку (отбрасываем родительские)

if __name__ == "__main__":
    desc = '''Языки программирования - Лабораторная работа №1 - Утилита архиватора на Python
              Выполнил: студент гр. 932201 Лозовой П.А.'''

    # Создание парсера для консольной строки
    # formatter_class позволяет выводить описание desc так как оно есть,
    # без форматирования по умолчанию (растягивание на все окно консоли,
    # игнорирует форматирование в самой строке)
    parser = argparse.ArgumentParser(
        add_help=False,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        usage='%(prog)s filename [--src SRC [SRC ..]] [--dst DST] [options]',
        description=desc)
    parser.add_argument(
        '-h', '--help',
        action='help',
        default=argparse.SUPPRESS,
        help='Показывает это сообщение.')
    parser.add_argument(
        '--src',
        nargs='+',
        help='Архивируемые файлы/директории.')
    parser.add_argument(
        '--dst',
        nargs=1,
        help='Директория архива или его содержимого (при распаковке)')
    parser.add_argument(
        '-de', '--decompress',
        action='store_true',
        help='Распаковать архив.')
    parser.add_argument(
        '-b', '--benchmark',
        action='store_true',
        help='Показывает время выполнения задачи.')
    parser.add_argument(
        'filename',
        help='Имя архива (обязательно указывается расширение: .zst или .bz2)')

    # Парсинг аргументов, значения по умолчанию
    args = parser.parse_args()

    src         = args.src if args.src is not None else os.listdir(os.getcwd()) # Файлы/директории на архивирование (по умолчанию - все в текущей директории)
    dst         = args.dst[0] if args.dst is not None else os.getcwd()          # Директория архива (по умолчанию текущая директория)
    decompress  = args.decompress                                               # Флаг распаковки (--src игнорируется)
    benchmark   = args.benchmark                                                # Флаг benchmark
    filename    = args.filename                                                 # Имя архива

    # Проверка ошибок в аргументах
    # Получаем имя архива без расширения и само расширение
    try:
        filename_short, extension = filename.split('.')
    except ValueError:
        print('Ошибка: Некорректное имя архива')
        quit()
    # Проверка расширения архива
    if extension not in ['zst', 'bz2']:
        print('Ошибка: расширение файла должно быть .zst или .bz2')
        quit()
    # Проверка доступа к файлам/директориям SRC
    for s in src:
        if not os.path.exists(s):
            print(f'Ошибка: {s} не найден.')
            quit()
        if not os.access(s, os.R_OK):
            print(f'Ошибка: к {s} нет доступа.')
            quit()
    # Проверка директории DST  
    # Создание папки dst (если ее нет)
    if not os.path.isdir(dst):
        try:
            os.makedirs(dst)
        except OSError:
            print(f'Ошибка: директорию {dst} невозможно создать.')
            quit()
    elif not os.access(dst, os.W_OK):
        print(f'Ошибка: к папке {s} нет доступа.')
        quit()
    # Проверка, что архив filename существует, если указан -de
    if decompress and not os.path.exists(filename):
        print(f'Ошибка: файл {filename} не найден.')
        quit()
        
    # Архивация и распаковка реализованы через модуль tarfile
    # Распаковка
    if decompress:
        if args.src is not None:
            print('Предупреждение: осуществляется распаковка, однако указаны файлы на архивацию (--src)')
        compression = 'r:' + extension
        if benchmark:
            # Вычисляем время выполнения
            time = get_benchmark(tar_decompress, dst, filename, compression)
            text = 'Архив успешно распакован за '
            print_benchmark(time, text)
        else:
            tar_decompress(dst, filename, compression)
    # Архивация
    else:
        compression = 'w:' + extension
        if benchmark:
            # Вычисляем время выполнения
            time = get_benchmark(tar_compress, src, dst + '\\' + filename, compression)
            text = 'Архив успешно запакован за '
            print_benchmark(time, text)
        else:
            tar_compress(src, dst + '\\' + filename, compression)
        

