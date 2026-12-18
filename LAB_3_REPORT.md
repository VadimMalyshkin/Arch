# Лабораторная работа №3. Принципы проектирования на уровне методов и классов

## Титульный блок

| Поле | Значение |
|---|---|
| **Учащийся** | Малышкин Вадим Денисович |
| **Группа** | РИС-23-2 |
| **Вариант** | Собственная тема: FormCheck - система оценки техники силовых упражнений по видео |
| **Ссылка на работу №1** | [LAB_1_REPORT.md](./LAB_1_REPORT.md) |
| **Ссылка на работу №2** | [LAB_2_REPORT.md](./LAB_2_REPORT.md) |
| **Хранилище** | [github.com/VadimMalyshkin/Arch](https://github.com/VadimMalyshkin/Arch) |
| **Выбранный вариант использования** | UC-04 [FR-04] Проанализировать подход |

**Тема:** Использование принципов проектирования на уровне методов и классов.

**Цель:** Получить опыт проектирования и реализации модулей с использованием принципов KISS, YAGNI, DRY, SOLID и других.

---

## Краткое описание выбранного варианта использования

Выбран вариант использования UC-04 «Проанализировать подход»: спортсмен выбирает упражнение и загруженное видео, а система проверяет данные и ставит видео в очередь на анализ. Он выбран потому, что в нём больше всего деловой логики: нужно проверить права на видео, упражнение из каталога, формат, размер, длительность и качество файла (FR-04, FR-05), решить, нужно ли сравнение с эталоном (FR-10), сохранить анализ и отправить задачу воркеру. В сценарии участвуют компоненты API-сервера из ЛР №2: API Routers, AccessPolicy, AnalysisService, Domain Model, Repositories, StorageClient и TaskPublisher.

---

## Оглавление

1. [Диаграмма контейнеров](#1-диаграмма-контейнеров)
2. [Диаграмма компонентов](#2-диаграмма-компонентов)
3. [Диаграмма последовательности](#3-диаграмма-последовательности)
4. [Модель базы данных](#4-модель-базы-данных)
5. [Применение основных принципов разработки](#5-применение-основных-принципов-разработки)
6. [Дополнительные принципы разработки](#6-дополнительные-принципы-разработки)

---

## 1. Диаграмма контейнеров

Ниже приведена диаграмма контейнеров из ЛР №2. Оранжевым на ней выделен контейнер, код которого показан в этой работе. Исходный код диаграммы лежит в файле [docs/c4/lab3-containers.puml](./docs/c4/lab3-containers.puml).

![Диаграмма контейнеров](./docs/c4/lab3-containers.png)

Детализируется контейнер API-сервер (Python 3.12, FastAPI). Через него проходит весь сценарий UC-04 до постановки задачи в очередь, а дальше видео обрабатывает воркер анализа.

---

## 2. Диаграмма компонентов

На диаграмме компонентов API-сервера из ЛР №2 выделены компоненты, через которые проходит срез UC-04. При реализации из AnalysisService в отдельный компонент Domain Model вынесены сущность Analysis и правила проверки видео, чтобы служба только управляла сценарием, а правила можно было проверять отдельно. Исходный код диаграммы лежит в файле [docs/c4/lab3-components-api.puml](./docs/c4/lab3-components-api.puml).

![Диаграмма компонентов](./docs/c4/lab3-components-api.png)

Весь код лежит в папке [api](./api), пути в таблице указаны от неё.

| № | Компонент | Роль | Функциональное требование | Файл с кодом |
|---|---|---|---|---|
| [1] | API Routers | Controllers (API Layer) | FR-04 | `formcheck_api/api/routers/analyses.py`, `formcheck_api/api/schemas.py`, `formcheck_api/api/auth.py`, `formcheck_api/api/errors.py` |
| [2] | AccessPolicy | Domain Service | FR-04, NFR-03 | `formcheck_api/domain/access_policy.py` |
| [3] | AnalysisService | Application Service | FR-04, FR-05, FR-10 | `formcheck_api/services/analysis_service.py`, `formcheck_api/services/ports.py` |
| [4] | Domain Model | Domain Model | FR-04, FR-05 | `formcheck_api/domain/analysis.py`, `formcheck_api/domain/video_rules.py` |
| [5] | Repositories | Repositories | - | `formcheck_api/adapters/db/repositories.py`, `formcheck_api/adapters/db/models.py` |
| [6] | StorageClient | Integration | FR-04 | `formcheck_api/adapters/storage.py` |
| [7] | TaskPublisher | Message Publisher | FR-04 | `formcheck_api/adapters/task_publisher.py` |

Конкретные реализации компонентов собираются вместе в файле `formcheck_api/api/dependencies.py`, а приложение создаётся в `formcheck_api/main.py`.

Код проверен тестами на pytest (папка `api/tests`). Тесты проходят весь срез через HTTP: от запроса к API до записи строки в базу. Вместо PostgreSQL используется SQLite в памяти с той же схемой, а вместо SeaweedFS и RabbitMQ используются реализации портов в памяти. Для запуска нужно в папке `api` установить зависимости из `requirements.txt` и выполнить `python -m pytest`. Результат запуска: `24 passed`. Сервер запускается командой `uvicorn formcheck_api.main:app`, для работы ему нужны PostgreSQL, SeaweedFS и RabbitMQ.

---

## 3. Диаграмма последовательности

На диаграмме показан запуск анализа по UC-04: от нажатия кнопки «Анализировать» в веб-приложении до ответа API. Все участники - это контейнеры и компоненты с диаграмм из разделов 1 и 2. Исходный код диаграммы лежит в файле [docs/sequence.puml](./docs/sequence.puml).

![Диаграмма последовательности](./docs/sequence.png)

**Пояснения к сценарию:**

Веб-приложение отправляет POST /api/analyses с токеном и данными видео. Роутер берёт user_id из токена и через AccessPolicy проверяет, что видео лежит в папке этого пользователя, иначе сразу возвращается 403. Дальше AnalysisService читает упражнение из базы, получает размер и тип файла из хранилища и передаёт всё в Domain Model, которая возвращает список проблем с видео. Если список не пустой, клиент получает 422 с причинами (альтернативный поток 5а из ЛР №1). Если видео подходит, служба проверяет, есть ли у пользователя эталон, создаёт анализ со статусом queued, сохраняет его в базу, публикует задачу в RabbitMQ и возвращает клиенту 202 с номером анализа.

---

## 4. Модель базы данных

Модель построена для всей системы, а не только для среза. В коде описаны только таблицы и столбцы, которые нужны UC-04 (users, exercises, reference_repetitions, analyses). Исходный код картинки лежит в файле [docs/db-classes.puml](./docs/db-classes.puml).

![Базы данных](./docs/db-classes.png)

```mermaid
erDiagram
    users ||--o{ analyses : "загружает"
    exercises ||--o{ analyses : "упражнение"
    model_versions |o--o{ analyses : "оценён моделью"
    exercises ||--|{ error_types : "каталог ошибок"
    analyses ||--o{ repetitions : "делится на"
    error_types |o--o{ repetitions : "ошибка"
    users ||--o{ reference_repetitions : "эталон"
    exercises ||--o{ reference_repetitions : "упражнение эталона"
    users ||--o{ coach_access : "спортсмен открывает"
    users ||--o{ coach_access : "тренер получает"
    repetitions ||--o{ comments : "комментарий"
    users ||--o{ comments : "пишет тренер"
    repetitions ||--o{ labels : "метка"
    users ||--o{ labels : "ставит разметчик"
    error_types |o--o{ labels : "тип ошибки"
    users ||--o{ model_versions : "загружает админ"
    users {
        uuid id PK "NOT NULL"
        varchar email UK "NOT NULL"
        varchar password_hash "NULL"
        varchar yandex_id UK "NULL"
        varchar role "NOT NULL"
        timestamptz pd_consent_at "NOT NULL"
        boolean training_consent "NOT NULL"
        timestamptz created_at "NOT NULL"
    }
    coach_access {
        uuid athlete_id PK, FK "NOT NULL"
        uuid coach_id PK, FK "NOT NULL"
        timestamptz granted_at "NOT NULL"
    }
    exercises {
        smallint id PK "NOT NULL"
        varchar code UK "NOT NULL"
        varchar name "NOT NULL"
        jsonb config "NOT NULL"
        boolean is_active "NOT NULL"
    }
    error_types {
        integer id PK "NOT NULL"
        smallint exercise_id FK "NOT NULL, UK (exercise_id, code)"
        varchar code "NOT NULL, UK (exercise_id, code)"
        varchar name "NOT NULL"
        text recommendation "NOT NULL"
    }
    reference_repetitions {
        integer id PK "NOT NULL"
        uuid user_id FK "NOT NULL, UK (user_id, exercise_id)"
        smallint exercise_id FK "NOT NULL, UK (user_id, exercise_id)"
        varchar video_key UK "NOT NULL"
        bytea keypoints "NULL"
        timestamptz created_at "NOT NULL"
    }
    model_versions {
        integer id PK "NOT NULL"
        varchar version UK "NOT NULL"
        varchar file_key UK "NOT NULL"
        numeric macro_f1 "NULL"
        boolean is_active "NOT NULL"
        uuid uploaded_by FK "NOT NULL"
        timestamptz uploaded_at "NOT NULL"
    }
    analyses {
        uuid id PK "NOT NULL"
        uuid user_id FK "NOT NULL"
        smallint exercise_id FK "NOT NULL"
        integer model_version_id FK "NULL"
        varchar video_key UK "NOT NULL"
        numeric video_duration_s "NOT NULL"
        varchar status "NOT NULL"
        boolean compare_with_reference "NOT NULL"
        bytea keypoints "NULL"
        timestamptz created_at "NOT NULL"
        timestamptz finished_at "NULL"
    }
    repetitions {
        bigint id PK "NOT NULL"
        uuid analysis_id FK "NOT NULL, UK (analysis_id, number)"
        smallint number "NOT NULL, UK (analysis_id, number)"
        integer start_frame "NOT NULL"
        integer end_frame "NOT NULL"
        integer error_type_id FK "NULL"
        varchar problem_joint "NULL"
        smallint similarity "NULL"
    }
    comments {
        bigint id PK "NOT NULL"
        bigint repetition_id FK "NOT NULL"
        uuid coach_id FK "NOT NULL"
        varchar text "NOT NULL"
        timestamptz created_at "NOT NULL"
    }
    labels {
        bigint id PK "NOT NULL"
        bigint repetition_id FK "NOT NULL, UK (repetition_id, labeler_id)"
        uuid labeler_id FK "NOT NULL, UK (repetition_id, labeler_id)"
        integer error_type_id FK "NULL"
        timestamptz created_at "NOT NULL"
    }
```

**Пояснения:**

В модели 10 сущностей. Главная - analyses: у каждого анализа ровно один пользователь и одно упражнение, а версия модели может отсутствовать (0..1), пока воркер не начал оценку. Анализ делится на повторения (0..*, потому что в видео может не найтись ни одного повторения), а у повторения ошибка необязательна (0..1): если ошибки нет, повторение выполнено правильно. У каждого упражнения есть каталог хотя бы из одной ошибки (1..*), без него упражнение нельзя оценивать. Связь многие-ко-многим между спортсменами и тренерами (FR-12) сделана через таблицу coach_access, а между разметчиками и повторениями (FR-15) через таблицу labels.

---

## 5. Применение основных принципов разработки

Все пути ниже указаны от папки `api/formcheck_api`. Сначала приведена сводная таблица, а ниже по каждому принципу показан фрагмент кода.

| Принцип | Где применён | Фрагмент | Что даёт |
|---|---|---|---|
| KISS | `adapters/storage.py` | `S3VideoStorage.stat` | Размер и тип видео берутся одним запросом HEAD, файл до 300 МБ не скачивается |
| YAGNI | `adapters/db/models.py` | 4 таблицы из 10 | Нет кода, который пока не нужен: остальные таблицы, общий репозиторий, кэш, WebSocket |
| DRY | `api/errors.py` | `HTTP_STATUS`, `handle_formcheck_error` | Ошибки переводятся в HTTP-ответы в одном месте для всех роутеров |
| SRP | `api/routers/analyses.py`, `services/analysis_service.py`, `domain/video_rules.py`, `adapters/db/repositories.py` | функция `start_analysis` в роутере | У каждого модуля одна причина для изменения |
| OCP | `domain/video_rules.py` | `DEFAULT_RULES`, `find_video_problems` | Новая проверка видео добавляется новым классом без изменения службы |
| LSP | `tests/test_exercise_reader_contract.py` | общие тесты для двух реализаций ExerciseReader | Реализацию в памяти можно подставить вместо SQLAlchemy без изменения поведения |
| ISP | `services/ports.py` | `ExerciseReader`, `VideoMetadataReader` и другие порты | Служба видит только нужные ей методы |
| DIP | `services/analysis_service.py`, `api/dependencies.py` | конструктор `AnalysisService`, `get_analysis_service` | Служба не зависит от SQLAlchemy, boto3 и Celery, реализации подставляются снаружи |

### 5.1 KISS - «делай проще»

**Где:** `adapters/storage.py`.

```python
def stat(self, key: str) -> StoredObject | None:
    try:
        head = self._client.head_object(Bucket=self._bucket, Key=key)
    except ClientError as exc:
        if exc.response["Error"]["Code"] in _MISSING_CODES:
            return None
        raise
    return StoredObject(size_bytes=head["ContentLength"], content_type=head.get("ContentType", ""))
```

**Что даёт:** API не скачивает видео до 300 МБ и не разбирает его, а получает размер и тип файла одним запросом HEAD к хранилищу. Длительность и разрешение приходят от веб-приложения, а воркер всё равно читает кадры и заметит подмену, поэтому сложная проверка файла в API не нужна.

### 5.2 YAGNI - «не понадобится - не делай»

**Где:** `adapters/db/models.py` и то, что сознательно не реализовано.

```python
"""Таблицы БД, которые нужны срезу UC-04. Полная модель данных показана в ERD (docs/db-classes.puml)."""

class ExerciseRow(Base):
    __tablename__ = "exercises"
    ...
```

**Что даёт:** в коде описаны только 4 таблицы из 10, которые нужны срезу, остальные появятся вместе со своими вариантами использования. Также не сделаны общий базовый репозиторий с CRUD, Unit of Work, кэш упражнений и уведомления по WebSocket: при нагрузке до 300 анализов в сутки (A-06) хватает простых запросов и опроса статуса.

### 5.3 DRY - «не повторяйся»

**Где:** `api/errors.py`.

```python
HTTP_STATUS = {AccessDenied: 403, NotFound: 404, InvalidVideo: 422, QueueUnavailable: 503}


async def handle_formcheck_error(request: Request, exc: FormCheckError) -> JSONResponse:
    return JSONResponse(
        status_code=HTTP_STATUS.get(type(exc), 400),
        content={"error": exc.code, "message": exc.message, "details": exc.details},
    )
```

**Что даёт:** перевод ошибок в HTTP-ответы описан один раз для всех роутеров, поэтому в роутерах нет одинаковых блоков try/except, а формат ответа с ошибкой везде одинаковый. Так же лимиты видео (300 МБ, 2 минуты, 720p) заданы константами в `domain/video_rules.py` и подставляются в тексты ошибок, а не дублируются числами.

### 5.4 SRP - принцип единственной ответственности

**Где:** `api/routers/analyses.py`, `services/analysis_service.py`, `domain/video_rules.py`, `adapters/db/repositories.py`.

```python
@router.post("", status_code=202, response_model=AnalysisCreated)
def start_analysis(
    body: StartAnalysisRequest,
    user_id: UUID = Depends(get_current_user_id),
    service: AnalysisService = Depends(get_analysis_service),
) -> AnalysisCreated:
    ensure_video_owner(user_id, body.video_key)
    analysis = service.start_analysis(StartAnalysisCommand(user_id=user_id, **body.model_dump()))
    return AnalysisCreated(
        analysis_id=analysis.id,
        status=analysis.status,
        compare_with_reference=analysis.compare_with_reference,
    )
```

**Что даёт:** у каждого модуля одна причина для изменения. Роутер отвечает только за HTTP (тело запроса, токен, код ответа), служба за порядок шагов сценария, `video_rules.py` за требования к видео, репозитории за SQL. Например, если поменяется лимит длительности, изменится только `video_rules.py`, а если поменяется база, то только репозитории.

### 5.5 OCP - принцип открытости/закрытости

**Где:** `domain/video_rules.py`.

```python
class DurationRule:
    def check(self, video: VideoInfo) -> str | None:
        if video.duration_s > MAX_DURATION_S:
            return f"Видео длиннее {MAX_DURATION_S // 60} минут"
        return None


DEFAULT_RULES: tuple[VideoRule, ...] = (FormatRule(), SizeRule(), DurationRule(), ResolutionRule())


def find_video_problems(video: VideoInfo, rules: tuple[VideoRule, ...] = DEFAULT_RULES) -> list[str]:
    problems = (rule.check(video) for rule in rules)
    return [problem for problem in problems if problem is not None]
```

**Что даёт:** каждая проверка видео сделана отдельным правилом. Чтобы добавить, например, проверку частоты кадров из A-04, достаточно написать класс FpsRule и добавить его в DEFAULT_RULES, а функцию `find_video_problems` и AnalysisService менять не нужно.

### 5.6 LSP - принцип подстановки Барбары Лисков

**Где:** `tests/test_exercise_reader_contract.py` (реализации в `adapters/db/repositories.py` и `tests/fakes.py`).

```python
@pytest.fixture(params=["memory", "sql"])
def exercises(request, session):
    if request.param == "memory":
        return InMemoryExerciseRepository(EXERCISES)
    return SqlExerciseRepository(session)


def test_disabled_exercise_is_none(exercises):
    assert exercises.get_active(BENCH.id) is None
```

**Что даёт:** у порта ExerciseReader две реализации: на SQLAlchemy и в памяти. Обе проходят одни и те же контрактные тесты: возвращают упражнение, а для выключенного или несуществующего упражнения возвращают None, а не выбрасывают исключение. Поэтому службу можно тестировать с реализацией в памяти, и это не меняет её поведение с настоящей базой. Тем же правилам следует S3VideoStorage: если файла нет, она возвращает None, а не ошибку boto3.

### 5.7 ISP - принцип разделения интерфейсов

**Где:** `services/ports.py`.

```python
class ExerciseReader(Protocol):
    def get_active(self, exercise_id: int) -> Exercise | None:
        """Упражнение из каталога или None, если его нет или оно выключено."""


class ReferenceReader(Protocol):
    def exists(self, user_id: UUID, exercise_id: int) -> bool: ...


class AnalysisWriter(Protocol):
    def save(self, analysis: Analysis) -> None: ...


class VideoMetadataReader(Protocol):
    def stat(self, key: str) -> StoredObject | None:
        """Размер и тип загруженного файла или None, если файла нет."""
```

**Что даёт:** службе анализа даны маленькие интерфейсы только с теми методами, которые ей нужны. Например, StorageClient в API умеет ещё выдавать подписанные ссылки и сохранять файлы моделей, но службе анализа виден только `stat`. Поэтому для тестов нужно реализовать один-два метода, а изменения в других методах хранилища службу не затрагивают.

### 5.8 DIP - принцип инверсии зависимостей

**Где:** `services/analysis_service.py` и `api/dependencies.py`.

```python
class AnalysisService:
    def __init__(
        self,
        exercises: ExerciseReader,
        references: ReferenceReader,
        analyses: AnalysisWriter,
        videos: VideoMetadataReader,
        tasks: AnalysisTaskPublisher,
        rules: tuple[VideoRule, ...] = DEFAULT_RULES,
    ) -> None:
```

```python
def get_analysis_service(
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> AnalysisService:
    return AnalysisService(
        exercises=SqlExerciseRepository(session),
        references=SqlReferenceRepository(session),
        analyses=SqlAnalysisRepository(session),
        videos=S3VideoStorage(_s3_client(settings.s3_endpoint), settings.s3_bucket),
        tasks=CeleryTaskPublisher(_celery(settings.broker_url)),
    )
```

**Что даёт:** служба зависит от интерфейсов из `services/ports.py`, а не от SQLAlchemy, boto3 и Celery. Конкретные классы выбираются в одном месте, в `api/dependencies.py`. В тестах там же подставляются реализации в памяти, а при замене SeaweedFS или RabbitMQ на другой сервис служба не меняется.

---

## 6. Дополнительные принципы разработки

### 6.1 BDUF - масштабное проектирование прежде всего

**Что это:** подход, при котором вся система полностью проектируется до начала разработки, вплоть до классов и методов.

**Применимость в проекте:** в FormCheck много неизвестного до сбора данных: какая точность получится у правил, DTW и классификатора и уложится ли MediaPipe в 60 секунд на процессоре (NFR-01, NFR-02). Если заранее спроектировать всё до классов, часть проекта придётся переделывать после первых экспериментов. При этом общую архитектуру (требования в ЛР №1 и C4 в ЛР №2) сделать заранее было полезно и недорого.

**Заключение:** отклоняем, потому что детали оценки техники зависят от результатов экспериментов. Заранее проектируется только общая архитектура, а классы проектируются по одному варианту использования, как срез UC-04 в этой работе.

### 6.2 SoC - разделение ответственности

**Что это:** принцип, по которому разные задачи решаются в разных частях системы, и каждая часть занимается своим.

**Применимость в проекте:** разделение есть на всех уровнях. Тяжёлый анализ видео вынесен в отдельный воркер, чтобы не мешать API (ЛР №2), а внутри API-сервера HTTP, сценарий, правила предметной области и доступ к базе лежат в разных слоях (api, services, domain, adapters).

**Заключение:** применяем, потому что без этого нельзя было бы отдельно масштабировать анализ, менять правила проверки и тестировать службу без базы и брокера.

### 6.3 MVP - минимально жизнеспособный продукт

**Что это:** первая версия продукта с минимальным набором функций, по которой уже можно получить отзывы от настоящих пользователей.

**Применимость в проекте:** границы первой версии заданы ещё в ЛР №1 через MoSCoW: 3 упражнения, обработка на сервере, требования с приоритетом Must. Анализ в реальном времени (FR-19) отложен, а жим лёжа (FR-20) не входит в первую версию. Для пилота на 100 пользователей (A-06) этого достаточно, чтобы проверить, нужна ли людям автоматическая оценка техники.

**Заключение:** применяем, потому что функций много, а главное, что нужно проверить, - будут ли пользователи доверять оценке. Это можно понять уже по первой версии с одним сценарием анализа.

### 6.4 PoC - доказательство концепции

**Что это:** небольшой эксперимент, который проверяет, что идея вообще работает, до того как на неё тратятся основные силы.

**Применимость в проекте:** самый большой риск FormCheck не в API, а в оценке техники: найдёт ли pose-модель точки при обычной съёмке на телефон, уложится ли анализ в 60 секунд без GPU и отличат ли правила, DTW и классификатор ошибки друг от друга. Это можно проверить отдельным скриптом на нескольких видео ещё до разработки воркера.

**Заключение:** применяем, но только для оценки техники. Для обычных функций вроде входа или загрузки видео PoC не нужен, так как это известные решения.
