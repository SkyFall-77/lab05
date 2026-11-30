# Лабораторная работа №5 — Docker

Приложение из lab02 контейнеризировано; добавлена миниатюра Pillow. Сравнены сборки, убраны wheels из итогового образа, настроен appuser. Проверены публикация Docker Hub, namespaces, лимиты и сеть. Compose запускает сервер изображений и проверяющий клиент.

Проверки: server healthy, client Exited (0), пять HTTP 200, PNG 800×600 и 400×300. Добавлен workflow автоматической проверки.

Особенности: исходный image.tar отсутствовал, сравнение выполнено с собственным исходным hello.tar; образ преподавателя загружен для ARM64.

Отчёт: https://gist.github.com/SkyFall-77/3523e321d6c62a9436fca9b827564be3

Docker Hub: https://hub.docker.com/r/skyfall7777/hello-appsec-world
