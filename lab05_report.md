# Лабораторная работа №5 — Docker: образы и контейнеры

**Автор:** Никита Акиньшин  
**GitHub:** SkyFall-77

**Задание:** https://course.geminishkv.tech/labs/basic/lab05/

**Репозиторий:** https://github.com/SkyFall-77/lab05

## Окружение

```text
Docker version 28.5.2+dfsg4, build 9cc6dea35e9a963f281434761c656fba4ac43aed
github.com/docker/buildx 0.29.1+ds1 0.29.1+ds1-4
Docker Compose version 2.40.3-3
```

## 1. Установка Docker и инструментов сборки

```bash
sudo apt update
sudo apt install -y docker.io docker-buildx docker-compose
sudo systemctl enable --now docker
```

Я установил Docker, Buildx и Compose. Флаг -y подтверждает установку пакетов, enable --now включает автозапуск и сразу запускает службу.

## 2. Сборка и запуск исходного приложения

```bash
cd ~/appsec/lab05/source
sudo docker buildx build --load -t hello-appsec-world .
sudo docker run hello-appsec-world
sudo docker run --rm -it hello-appsec-world
```

Я собрал исходное приложение hello.py. --load загружает результат в локальный Docker, -t задаёт тег, точка задаёт контекст. --rm удаляет контейнер после завершения, -it подключает интерактивный терминал. Приложение вывело Hello AppSec World и сведения о Python 3.11.18.

## 3. Аудит Dockerfile

```bash
cat source/Dockerfile
cat source/requirements.txt
```

Я проверил базовый образ, этапы сборки, COPY, зависимости, секреты и пользователя. В исходной версии отсутствовал USER, приложение запускалось от root. Результат аудита зафиксировал отдельным коммитом.

Сохранённый вывод: `docs/dockerfile-audit.md`.

```text
# Аудит исходного образа

- Базовый образ: официальный python:3.11-slim; digest в Dockerfile не закреплён.
- Используется двухэтапная сборка.
- Каталог /wheels остаётся в итоговом образе.
- COPY переносит конкретные файлы, COPY . . отсутствует.
- source/.dockerignore на момент аудита отсутствует.
- В проверенных Dockerfile, requirements.txt и hello.py секретов не обнаружено.
- Версии прямых зависимостей закреплены, транзитивных — не закреплены.
- Запуск выполняется от root: uid=0, gid=0.
- Размер образа: 144247264 байта.
- Количество слоёв файловой системы: 9.
- Наиболее тяжёлые слои: Debian 78.9 MB, Python 42.4 MB, зависимости 18.1 MB.
- Запуск приложения, docker save и docker load выполнены успешно.
```

## 4. Добавление .dockerignore

```bash
sudo docker buildx build --load --progress=plain -t hello-appsec-world ./source
```

Я сравнил сборки до и после добавления source/.dockerignore. Повторно переданный контекст приложения составил 65 байт в обоих случаях; ID и размер образа не изменились. BuildKit использовал кеш и копировал только необходимые файлы. При COPY . . без исключений в образ могли бы попасть архивы, история Git и файлы окружения.

Сохранённый вывод: `build-before-ignore.log`.

```text
#3 transferring context: 2B done
#7 transferring context: 65B 0.0s done
#13 writing image sha256:506c4bc4b11545add3c13739969fda72dad12d2fdfff22ec1b4f287f8382fa55 done
```

Сохранённый вывод: `build-after-ignore.log`.

```text
#3 transferring context: 101B done
#7 transferring context: 65B done
#13 writing image sha256:506c4bc4b11545add3c13739969fda72dad12d2fdfff22ec1b4f287f8382fa55 0.0s done
```

## 5. Перенос собственного Python-приложения

```bash
sudo docker buildx build --load -t hello-appsec-world:pygame ./source
sudo docker run --name lab05-pygame hello-appsec-world:pygame
sudo docker cp lab05-pygame:/tmp/lab05.png ./source/lab05.png
```

Я использовал pygamesteel_fixed.py из лабораторной №2. Добавил ограничение числа кадров, аргументы командной строки и сохранение PNG. Через SDL_VIDEODRIVER=dummy приложение работает без графического окна. Проверил отрисовку 60 кадров и PNG 800×600.

## 6. Сохранение, загрузка и сравнение архивов

```bash
sudo docker save -o hello.tar hello-appsec-world
sudo docker load -i hello.tar
sudo sha256sum hello.tar hello_with_pillow.tar
```

Я проверил save и load. -o задаёт выходной архив, -i — входной. В скачанном наборе материалов image.tar отсутствовал, поэтому сравнил собственный изменённый образ с ранее сохранённым исходным hello.tar. Сравнение с оригинальным image.tar преподавателя не выполнял. SHA-256 показывает различие архивов, но сам по себе не подтверждает безопасность.

Сохранённый вывод: `docs/image-archives.sha256`.

```text
dd0a8c5a6a56896dd321aa4ac7a9a9c42f802f90d601846dd59d9b050fa4f3ef  /home/kali/appsec/lab05/source/hello.tar
7e9b469610c5f9b5cd6a1f0e92d3b70821fc0a055870ea130ee771c70667e726  /home/kali/appsec/lab05/source/hello_with_pillow.tar
30e48722ead0e92b3aeb19ab6d7cae6e8a831ac7f38d9d10dc7f59a01ea5071c  /home/kali/appsec/lab05/source/hello_final.tar
```

## 7. Добавление библиотеки Pillow

```bash
cat source/requirements.txt
```

Я закрепил pygame==2.6.1 и Pillow==13.0.0. Через Pillow добавил создание миниатюры 400×300 с сохранением пропорций. Проверил исходный PNG 800×600 и миниатюру 400×300; приложение завершилось с кодом 0.

## 8. Повторная сборка и упаковка

```bash
sudo docker buildx build --load -t hello-appsec-world:pillow ./source
sudo docker save -o hello_with_pillow.tar hello-appsec-world:pillow
sudo docker load -i hello_with_pillow.tar
```

Я пересобрал приложение с Pillow, сохранил образ в tar и проверил его загрузку и запуск. Также сохранил финальный оптимизированный вариант в hello_final.tar. Архивы оставил локально, в Git записал контрольные суммы.

Сохранённый вывод: `docs/image-archives.sha256`.

```text
dd0a8c5a6a56896dd321aa4ac7a9a9c42f802f90d601846dd59d9b050fa4f3ef  /home/kali/appsec/lab05/source/hello.tar
7e9b469610c5f9b5cd6a1f0e92d3b70821fc0a055870ea130ee771c70667e726  /home/kali/appsec/lab05/source/hello_with_pillow.tar
30e48722ead0e92b3aeb19ab6d7cae6e8a831ac7f38d9d10dc7f59a01ea5071c  /home/kali/appsec/lab05/source/hello_final.tar
```

## 9. Сравнение слоёв и размеров

```bash
sudo docker history hello-appsec-world:single
sudo docker history hello-appsec-world:multi-wheels
sudo docker history hello-appsec-world:optimized
```

Я получил размеры 193918268, 215026148 и 193902847 байт соответственно. Неоптимизированная двухэтапная сборка сохраняла дополнительный слой wheels примерно на 21,1 МБ. Я заменил COPY wheels временным подключением RUN --mount. Число строк history не равно числу слоёв файловой системы: CMD и ENV представлены записями метаданных.

Сохранённый вывод: `docs/build-comparison.txt`.

```text
Tags=["hello-appsec-world:single"] SizeBytes=193918268 Layers=8 User=
Tags=["hello-appsec-world:multi-wheels","hello-appsec-world:pillow"] SizeBytes=215026148 Layers=9 User=
Tags=["hello-appsec-world:latest","hello-appsec-world:optimized"] SizeBytes=193902847 Layers=9 User=appuser:appuser
```

Сохранённый вывод: `docs/history-optimized.txt`.

```text
IMAGE          CREATED          CREATED BY                                      SIZE      COMMENT
9d4cb885c330   44 seconds ago   CMD ["python" "pygamesteel_fixed.py"]           0B        buildkit.dockerfile.v0
<missing>      44 seconds ago   USER appuser:appuser                            0B        buildkit.dockerfile.v0
<missing>      44 seconds ago   ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECO…   0B        buildkit.dockerfile.v0
<missing>      44 seconds ago   COPY pygamesteel_fixed.py . # buildkit          1.68kB    buildkit.dockerfile.v0
<missing>      44 seconds ago   RUN /bin/sh -c groupadd --gid 10001 appuser …   4.38kB    buildkit.dockerfile.v0
<missing>      45 seconds ago   RUN /bin/sh -c pip install --no-cache-dir --…   68.8MB    buildkit.dockerfile.v0
<missing>      55 seconds ago   COPY requirements.txt . # buildkit              29B       buildkit.dockerfile.v0
<missing>      55 seconds ago   WORKDIR /hello                                  0B        buildkit.dockerfile.v0
<missing>      6 days ago       CMD ["python3"]                                 0B        buildkit.dockerfile.v0
<missing>      6 days ago       RUN /bin/sh -c set -eux;  for src in idle3 p…   36B       buildkit.dockerfile.v0
<missing>      6 days ago       RUN /bin/sh -c set -eux;   savedAptMark="$(a…   42.5MB    buildkit.dockerfile.v0
<missing>      6 days ago       ENV PYTHON_SHA256=9120e0a653868f6e3698d36cdd…   0B        buildkit.dockerfile.v0
<missing>      6 days ago       ENV PYTHON_VERSION=3.11.18                      0B        buildkit.dockerfile.v0
<missing>      6 days ago       ENV GPG_KEY=A035C8C19219BA821ECEA86B64E628F8…   0B        buildkit.dockerfile.v0
<missing>      6 days ago       RUN /bin/sh -c set -eux;  apt-get update;  a…   3.81MB    buildkit.dockerfile.v0
<missing>      6 days ago       ENV LANG=C.UTF-8                                0B        buildkit.dockerfile.v0
<missing>      6 days ago       ENV PATH=/usr/local/bin:/usr/local/sbin:/usr…   0B        buildkit.dockerfile.v0
<missing>      7 days ago       # debian.sh --arch 'amd64' out/ 'trixie' '@1…   78.8MB    debuerreotype 0.17
```

## 10. Запуск от непривилегированного пользователя

```bash
sudo docker run --rm hello-appsec-world:optimized whoami
sudo docker run --rm hello-appsec-world:optimized id
```

Я создал appuser с UID/GID 10001 и добавил USER appuser:appuser. Приложение читает код и сохраняет изображения в /tmp, поэтому привилегии root во время работы ему не нужны.

Сохранённый вывод: `docs/runtime-user.txt`.

```text
uid=10001(appuser) gid=10001(appuser) groups=10001(appuser)
```

Сохранённый вывод: `docs/run-optimized.log`.

```text
pygame 2.6.1 (SDL 2.28.4, Python 3.11.18)
Hello from the pygame community. https://www.pygame.org/contribute.html
Saved preview: /tmp/lab05-preview.png
Rendered frames: 60
Video driver: dummy
Saved image: /tmp/lab05.png
```

## 11. Публикация в Docker Hub и получение образа преподавателя

```bash
docker login -u skyfall7777
sudo docker tag hello-appsec-world:optimized skyfall7777/hello-appsec-world:lab05
sudo docker --config "$HOME/.docker" push skyfall7777/hello-appsec-world:lab05
sudo docker pull --platform=linux/arm64 geminishkvdev/hello-appsec-world:latest
```

Я опубликовал образ в skyfall7777/hello-appsec-world:lab05. Для push через sudo указал пользовательский каталог конфигурации, где был выполнен вход. Образ преподавателя не содержал amd64-варианта; я проверил манифест и загрузил ARM64-вариант. Запись unknown/unknown относится к манифесту аттестации.

Сохранённый вывод: `docs/published-image.txt`.

```text
ID=sha256:9d4cb885c330af5cfa250f0e86fea218e7653dca6d4ac30e8b1c5374a98be0db User=appuser:appuser Digests=["skyfall7777/hello-appsec-world@sha256:e1582cb9b9e69f94767d1bb13b30ec550008e43a73e0f650e9604eeb0b927f9a"]
```

Сохранённый вывод: `docs/teacher-manifest.txt`.

```text
Name:      docker.io/geminishkvdev/hello-appsec-world:latest
MediaType: application/vnd.oci.image.index.v1+json
Digest:    sha256:f9db3113962ac3bb47d0123dc8f16b2baa3a27fdef5db67b0d1bd0d6c7bdcdf2
           
Manifests: 
  Name:        docker.io/geminishkvdev/hello-appsec-world:latest@sha256:5a7574e06205b4ec8b889246fab8f9af7e8a2755fb461bd3f93ec9daef71b51b
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    linux/arm64
               
  Name:        docker.io/geminishkvdev/hello-appsec-world:latest@sha256:37d0bee314a3054737d383c04b7f451f6361749f64aa1f1f43f235394ccd3930
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    unknown/unknown
  Annotations: 
    vnd.docker.reference.digest: sha256:5a7574e06205b4ec8b889246fab8f9af7e8a2755fb461bd3f93ec9daef71b51b
    vnd.docker.reference.type:   attestation-manifest
```

Сохранённый вывод: `docs/teacher-image.txt`.

```text
ID=sha256:f386bd63aa82e8393bdd081873b60fa5d8938ffb1b7f53bed6bbbd947358f847 Platform=linux/arm64 Cmd=["python","hello.py"]
```

## 12. Изучение изоляции Ubuntu

```bash
uname -r
sudo docker run -it --rm ubuntu:24.04 /bin/bash
whoami
id
ps aux
cat /etc/os-release
uname -r
hostname
ls -l /proc/1/ns/
```

Я выполнил внутренние команды в контейнере Ubuntu. Увидел root, bash с PID 1 и процесс ps. Пользовательское окружение — Ubuntu 24.04.5 LTS, ядро — 6.16.8+kali-amd64, такое же, как у Kali. PID namespace ограничивает видимость процессов, UTS — hostname, mnt — представление монтирований. Одинаковое ядро не означает одинаковое пользовательское окружение.

## 13. Проверка ресурсных лимитов

```bash
sudo docker run -d --name stress-test --memory=64m --cpus=0.5 ubuntu:24.04 sleep 300
sudo docker stats stress-test --no-stream
sudo docker rm -f stress-test
```

Я установил лимит 64 МиБ RAM и квоту 0,5 CPU. -d запускает контейнер в фоне, --no-stream показывает один снимок статистики, rm -f удаляет тестовый контейнер с остановкой. При исчерпании доступной памяти с учётом разрешённого swap возможен OOM-kill; CPU-квота ограничивает процессорное время. Низкое потребление sleep не является нагрузочным испытанием.

Сохранённый вывод: `docs/resource-stats.txt`.

```text
CONTAINER ID   NAME          CPU %     MEM USAGE / LIMIT   MEM %     NET I/O       BLOCK I/O   PIDS
1f037c966e3a   stress-test   0.00%     392KiB / 64MiB      0.60%     806B / 126B   0B / 0B     1
```

Сохранённый вывод: `docs/resource-limits.txt`.

```text
MemoryBytes=67108864 NanoCPUs=500000000
```

## 14. Проверка созданных контейнеров

```bash
sudo docker ps -a --filter name=first --filter name=second
```

Я создал first из собственного образа и second из ARM64-образа преподавателя. Оба имели статус Created. Создание контейнера ещё не запускает приложение; для запуска ARM64-кода на amd64 потребовалась бы подходящая среда исполнения или эмуляция.

Сохранённый вывод: `docs/created-containers.txt`.

```text
CONTAINER ID   IMAGE                                     COMMAND                  CREATED         STATUS    PORTS     NAMES
9bcc43ff2d28   geminishkvdev/hello-appsec-world:latest   "python hello.py"        1 second ago    Created             second
5a0247ae1849   hello-appsec-world:optimized              "python pygamesteel_…"   3 minutes ago   Created             first
```

## 15. Проверка Docker-сети и DNS

```bash
sudo docker network create lab05-net
sudo docker run -d --name net-a --network lab05-net nginx:stable
sudo docker run --rm --network lab05-net ubuntu:24.04 bash
sudo docker rm -f net-a
sudo docker network rm lab05-net
```

Я проверил связь из второго контейнера после установки iputils-ping. Встроенный DNS 127.0.0.11 разрешил net-a в 172.18.0.2. Получил три ответа без потерь и HTTP 200 от Nginx. --network подключает контейнер к указанной сети; -p для связи внутри этой сети не требуется.

Сохранённый вывод: `docs/network-test.log`.

```text
Selecting previously unselected package iputils-ping.
Preparing to unpack .../iputils-ping_3%3a20240117-1ubuntu0.1_amd64.deb ...
Unpacking iputils-ping (3:20240117-1ubuntu0.1) ...
Setting up libcap2-bin (1:2.66-5ubuntu2.4) ...
Setting up iputils-ping (3:20240117-1ubuntu0.1) ...
# Generated by Docker Engine.
# This file can be edited; Docker Engine will not make further changes once it
# has been modified.

nameserver 127.0.0.11
options ndots:0

# Based on host file: '/etc/resolv.conf' (internal resolver)
# ExtServers: [host(10.0.2.3)]
# Overrides: []
# Option ndots from: internal
172.18.0.2      net-a
PING net-a (172.18.0.2) 56(84) bytes of data.
64 bytes from net-a.lab05-net (172.18.0.2): icmp_seq=1 ttl=64 time=0.000 ms
64 bytes from net-a.lab05-net (172.18.0.2): icmp_seq=2 ttl=64 time=3.90 ms
64 bytes from net-a.lab05-net (172.18.0.2): icmp_seq=3 ttl=64 time=4.39 ms

--- net-a ping statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 2128ms
rtt min/avg/max/mdev = 0.000/2.762/4.388/1.963 ms
```

Сохранённый вывод: `docs/network-http.txt`.

```text
HTTP status: 200
```

## 16. Запуск исходного Compose

```bash
sudo docker compose config --quiet
sudo docker compose up --build -d
sudo docker compose ps -a
```

Я проверил конфигурацию и запустил исходные server и client. --build собирает образы, -d запускает стенд в фоне, ps -a показывает и завершившиеся сервисы.

Сохранённый вывод: `docs/compose-baseline-status.txt`.

```text
NAME             IMAGE          COMMAND              SERVICE   CREATED          STATUS          PORTS
lab05-client-1   lab05-client   "python client.py"   client    13 seconds ago   Up 12 seconds   
lab05-server-1   lab05-server   "python app.py"      server    13 seconds ago   Up 12 seconds   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
```

## 17. Проверка HTTP-приложения

```bash
curl --fail -sS -D docs/compose-baseline-headers.txt -o docs/compose-baseline-page.html http://127.0.0.1:8000/
```

Я получил HTTP 200 и открыл страницу в браузере Kali. -D сохраняет заголовки, -o — тело ответа, --fail делает HTTP-ошибку ошибкой команды, -sS убирает индикатор прогресса, сохраняя сообщения об ошибках. Запрос favicon.ico вернул 404; это относится к значку вкладки.

Сохранённый вывод: `docs/compose-baseline-headers.txt`.

```text
HTTP/1.1 200 OK
Server: Werkzeug/2.3.7 Python/3.11.18
Date: Mon, 30 Nov 2026 21:40:11 GMT
Content-Type: text/html; charset=utf-8
Content-Length: 761
Connection: close
```

Сохранённый вывод: `docs/compose-baseline-server.log`.

```text
server-1  |  * Serving Flask app 'app'
server-1  |  * Debug mode: off
server-1  | WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
server-1  |  * Running on all addresses (0.0.0.0)
server-1  |  * Running on http://127.0.0.1:8000
server-1  |  * Running on http://172.18.0.2:8000
server-1  | Press CTRL+C to quit
server-1  | 172.18.0.3 - - [30/Nov/2026 21:39:52] "GET / HTTP/1.1" 200 -
server-1  | 172.18.0.1 - - [30/Nov/2026 21:40:11] "GET / HTTP/1.1" 200 -
server-1  | 172.18.0.1 - - [30/Nov/2026 21:40:31] "GET / HTTP/1.1" 200 -
server-1  | 172.18.0.1 - - [30/Nov/2026 21:40:31] "GET /favicon.ico HTTP/1.1" 404 -
```

## 18. Остановка и очистка стенда

```bash
sudo docker compose down
```

Я остановил стенд и удалил контейнеры и сеть проекта Compose. Образы и файлы репозитория сохранились. После проверки доработанного стенда повторно выполнил down.

Сохранённый вывод `docs/compose-final-down.log` отсутствует или пуст.

## 19. Доработка Compose и Python-скриптов

```bash
sudo docker compose up --build -d
sudo docker compose ps -a
sudo docker compose logs --no-color client
curl --fail http://127.0.0.1:8000/info
```

Я встроил собственное приложение в HTTP-сервер. Сервер запускает Pygame/Pillow и отдаёт страницу, состояние готовности, метаданные и PNG. Клиент получает адрес server через DNS и выполняет пять запросов с тайм-аутом. Healthcheck и condition: service_healthy обеспечивают ожидание готовности. Получил server healthy, client Exited (0), все HTTP-запросы 200 и размеры 800×600 и 400×300. Команда compose wait не нашла контейнеры; результат подтвердил через ps, журнал клиента и HTTP.

Сохранённый вывод: `docs/compose-final-status.txt`.

```text
NAME             IMAGE          COMMAND              SERVICE   CREATED          STATUS                      PORTS
lab05-client-1   lab05-client   "python client.py"   client    42 seconds ago   Exited (0) 35 seconds ago   
lab05-server-1   lab05-server   "python app.py"      server    42 seconds ago   Up 41 seconds (healthy)     127.0.0.1:8000->8000/tcp
```

Сохранённый вывод: `docs/compose-final-client.log`.

```text
client-1  | DNS: server -> 172.18.0.2
client-1  | GET /: HTTP 200, bytes=562
client-1  | GET /health: HTTP 200, bytes=15
client-1  | GET /info: HTTP 200, bytes=76
client-1  | {"hostname": "e74c1356de33", "image_size": [800, 600], "preview_size": [400, 300]}
client-1  | GET /image: HTTP 200, bytes=9660
client-1  | GET /preview: HTTP 200, bytes=5813
client-1  | All HTTP requests completed successfully.
```

Сохранённый вывод: `docs/compose-final-info.json`.

```text
{"hostname":"e74c1356de33","image_size":[800,600],"preview_size":[400,300]}
```

## 20. История Git и сдача через pull request

```bash
git log --oneline
git push -u origin main
git push -u origin develop
```

Я выполнял работу в develop и создавал подписанные коммиты через git commit -S. Для сдачи публикую ветки и открываю pull request из develop в main. Одобрение работы выполняет преподаватель.

## 21. Оформление отчёта gist

```bash
gh gist create lab05_report.md --desc "Лабораторная работа №5 — Docker — Никита Акиньшин"
```

Я оформил отчёт от первого лица: команды, назначение флагов, наблюдения и сохранённый текстовый вывод. Для публикации использую GitHub CLI. Ссылку на gist добавляю в README и описание pull request.

## Дополнительные замечания

- В материалах отсутствовал исходный image.tar; использовал сохранённый hello.tar и явно отметил замену.
- Для Docker Hub потребовалось зеркало mirror.gcr.io.
- После проблем DHCP настроил отдельный статический профиль для VirtualBox NAT.
- Образ преподавателя доступен для ARM64; загрузил его с явным --platform.
- Токены доступа и Docker config.json в отчёт и репозиторий не включал.

## История коммитов реализации

```text
cea69da Serve pygame images and verify them through Compose networking
93c3bad Verify  Docker Compose application
59644cf Record registry, resource limits and network checks
222d8ca Optimize multi-stage image and run as appuser
aef3100 Compare single-stage and multi-stage builds
1854d10 Record Pillow image archive checksum
d71054d Add Pillow thumbnail generation
08801c4 Run lab02 pygame application in Docker
ddbf78f Add dockerignore and compare builds
ef916ab Dockerfile audit
343118c chore: import lab05 starter files
```
