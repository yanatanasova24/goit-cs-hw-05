import asyncio
import aiofiles
import aiofiles.os
import argparse
import logging
import shutil
from pathlib import Path

# логування у форматі час рівень повідомлення
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# обмеження одночасно виконуваних блоків щоб не перевантажити систему
MAX_CONCURRENT_COPIES = 10
COPY_SEMAPHORE = asyncio.Semaphore(MAX_CONCURRENT_COPIES)

# копіювання файлу
async def copy_file(src: Path, dest_folder: Path):
   
    async with COPY_SEMAPHORE:
        try:
            # визначити розширення без крапки або no_extension
            ext = src.suffix.lower().lstrip('.') or "no_extension"
            target_dir = dest_folder / ext

            # асинхронно створити папку куди класти
            await aiofiles.os.makedirs(target_dir, exist_ok=True)

            # шлях призначення
            dest_path = target_dir / src.name

            # взяти цикл подій і запустити блокуючу функцію в окремому потоці
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(None, shutil.copy2, str(src), str(dest_path))

            logging.info(f"Копійовано: {src} → {dest_path}")

        except Exception as e:
            logging.error(f"Помилка копіювання {src}: {e}")


# прочитання папки
async def read_folder(src_folder: Path, dest_folder: Path):
 
    # отримати event loop
    loop = asyncio.get_running_loop()

    # отримати список записів у папці в окремому потоці
    entries = await loop.run_in_executor(None, lambda: list(src_folder.iterdir()))

    tasks = []
    for entry in entries:
        # якщо підпапка зайти рекурсивно
        if entry.is_dir():
            tasks.append(read_folder(entry, dest_folder))
        # якщо файл створити таск копіювання
        elif entry.is_file():
            tasks.append(copy_file(entry, dest_folder))

    # якщо є таски запустити паралельно
    if tasks:
        await asyncio.gather(*tasks)


async def main():
    # прочитати аргументи командного рядка
    parser = argparse.ArgumentParser(description="Асинхронне сортування файлів за розширенням.")
    parser.add_argument("source", help="Шлях до вихідної папки")
    parser.add_argument("output", help="Шлях до цільової папки")
    args = parser.parse_args()

    source = Path(args.source).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()

    # перевірити шляхи
    if not source.exists():
        logging.error(f"Вихідна папка не існує: {source}")
        return
    if not source.is_dir():
        logging.error(f"Вихідний шлях не є директорією: {source}")
        return

    # створюємо цільову папку
    await aiofiles.os.makedirs(output, exist_ok=True)

    logging.info(f"Початок сортування файлів у: {source}")
    # запустити рекурсивне читання і копіювання
    await read_folder(source, output)
    logging.info(f"Сортування завершено. Результат у: {output}")


if __name__ == "__main__":
    asyncio.run(main())