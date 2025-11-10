import asyncio
from datetime import datetime
from pathlib import Path

import aiofiles
import aiofiles.os
import aiohttp

URL = 'https://api.thecatapi.com/v1/images/search'
BASE_DIR = Path(__file__).parent
CATS_DIR = BASE_DIR / 'cats'


# Определить асинхронную функцию для создания директории.
async def create_dir(dir_name):
    # Асинхронно создать директорию.
    await aiofiles.os.makedirs(
        dir_name,
        exist_ok=True
    )


async def list_dir(dir_name):
    # Асинхронно получить список файлов и поддиректорий в указанной директории.
    files_and_dirs = await aiofiles.os.listdir(dir_name)
    # Напечатать каждый элемент содержимого директории,
    # разделяя их переносом строки.
    print(*files_and_dirs, sep='\n')


# Асинхронная функция для получения нового изображения.
async def get_new_image_url():
    # Создать асинхронную сессию для выполнения HTTP-запроса.
    async with aiohttp.ClientSession() as session:
        # Выполнить асинхронный GET-запрос на указанный URL.
        response = await session.get(URL)

        # Проверить статус ответа
        if response.status != 200:
            print(f"Ошибка API: статус {response.status}")
            text = await response.text()
            print(f"Ответ сервера: {text}")
            return None

        # Проверить тип контента
        content_type = response.headers.get('content-type', '')
        if 'application/json' not in content_type:
            print(f"Неожиданный тип контента: {content_type}")
            text = await response.text()
            print(f"Ответ сервера: {text}")
            return None

        # Асинхронно получить тело ответа в формате JSON.
        data = await response.json()
        # Извлечь URL случайного изображения из ответа.
        random_cat = data[0]['url']
        # Вернуть URL изображения.
        return random_cat


# Асинхронная функция для загрузки файла по URL.
async def download_file(url):
    # Получить имя файла из URL.
    filename = url.split('/')[-1]
    # Создать асинхронную сессию для выполнения HTTP-запросов.
    async with aiohttp.ClientSession() as session:
        # Выполнить асинхронный GET-запрос по заданному URL.
        result = await session.get(url)
        # Открыть файл для записи в двоичном режиме в папке cats.
        async with aiofiles.open(f'cats/{filename}', 'wb') as f:
            # Прочитать содержимое ответа и записать его в файл.
            await f.write(await result.read())


async def download_new_cat_image():
    url = await get_new_image_url()
    if url is not None:
        await download_file(url)
    else:
        print("Пропускаем загрузку из-за ошибки получения URL")


# Главная асинхронная функция.
async def main():
    # Новое — тут создаётся директория с именем cats.
    await create_dir('cats')

    # Создать семафор для ограничения одновременных запросов (макс 10)
    semaphore = asyncio.Semaphore(10)

    async def limited_download():
        async with semaphore:
            await download_new_cat_image()

    # Создать список задач для асинхронного выполнения.
    tasks = [
        # Асинхронно выполнить функцию download_new_cat_image() 100 раз.
        asyncio.create_task(limited_download()) for _ in range(100)
    ]
    # Подождать, пока выполнятся все задачи.
    await asyncio.gather(*tasks, return_exceptions=True)


# Точка входа в программу.
if __name__ == '__main__':
    # Записать текущее время начала выполнения программы.
    start_time = datetime.now()

    # Запустить основную корутину и подождать, пока она завершится.
    asyncio.run(main())

    # Записать текущее время окончания выполнения программы.
    end_time = datetime.now()
    # Напечатать время выполнения программы.
    print(f'Время выполнения программы: {end_time - start_time}.')

    # Запустить асинхронную функцию list_dir.
    asyncio.run(list_dir(CATS_DIR))
