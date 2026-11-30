# Лабораторная работа №5 — Docker

Автор: Никита Акиньшин. GitHub: SkyFall-77.

Материалы задания: https://course.geminishkv.tech/labs/basic/lab05/

## Что реализовано

- Контейнеризация приложения из лабораторной №2.
- Pygame создаёт PNG 800×600, Pillow — миниатюру 400×300.
- Сравнение одноэтапной и двухэтапной сборки.
- Оптимизация образа и запуск от appuser, UID/GID 10001.
- Публикация образа в Docker Hub.
- Проверка namespaces, ресурсных лимитов и Docker DNS.
- Стенд Compose: HTTP-сервер и проверяющий клиент.

## Требования

Docker Engine с BuildKit и Docker Compose v2.
На Linux команды Docker при необходимости выполняются через sudo.

## Запуск

```bash
git clone --branch develop https://github.com/SkyFall-77/lab05.git
cd lab05
docker compose up --build -d
docker compose ps -a
docker compose logs client
```

В браузере на машине с Docker: http://127.0.0.1:8000/

Сервер запускает скрипт из source/, создаёт изображения и отдаёт их по HTTP.
Клиент ждёт готовности сервера, проверяет DNS и выполняет HTTP-запросы.
Нормальный итог: server — healthy, client — Exited (0).

## Проверка

```bash
curl --fail http://127.0.0.1:8000/health
curl --fail http://127.0.0.1:8000/info
```

В /info ожидаются image_size [800, 600] и preview_size [400, 300].

| Адрес | Назначение |
|---|---|
| / | Страница с изображениями |
| /health | Проверка готовности |
| /info | Размеры изображений и hostname |
| /image | Исходный PNG |
| /preview | Миниатюра PNG |

## Отдельный образ приложения

Docker Hub: https://hub.docker.com/r/skyfall7777/hello-appsec-world

```bash
docker run --rm skyfall7777/hello-appsec-world:lab05
```

Приложение создаёт изображения внутри контейнера и выводит результат в консоль.

Сборка из исходников:

```bash
docker buildx build --load -t hello-appsec-world ./source
docker run --rm hello-appsec-world
```

## Результаты сравнения

| Вариант | Размер, байт |
|---|---:|
| Одноэтапный | 193918268 |
| Двухэтапный с сохранёнными wheels | 215026148 |
| Оптимизированный | 193902847 |

В оптимизированной сборке wheels подключаются временно через RUN --mount.
Итоговый образ запускается от appuser.

## Структура

- source/ — исходное приложение, адаптация и варианты Dockerfile.
- server/ — сервер Flask.
- client/ — клиент Requests.
- docker-compose.yml — описание стенда.
- docs/ — журналы и результаты проверок.
- lab05_report.md — отчёт по пунктам задания.
- .github/workflows/check.yml — сборка и проверка стенда в GitHub Actions.

Архивы образов исключены из Git через .gitignore.

## Остановка

```bash
docker compose down
```

## Исходные материалы

Использованы материалы https://github.com/geminishkv/course_labs
и приложение из https://github.com/SkyFall-77/lab02.
Файлы LICENSE.md и NOTICE.md сохранены.

## Отчёт gist

https://gist.github.com/SkyFall-77/3523e321d6c62a9436fca9b827564be3
