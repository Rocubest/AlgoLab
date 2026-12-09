from django.conf import settings
from django.db import models


class Problem(models.Model):
    DIFFICULTY_CHOICES = [
        ("easy", "Лёгкая"),
        ("medium", "Средняя"),
        ("hard", "Сложная"),
    ]

    TOPIC_CHOICES = [
        ("dp", "Динамическое программирование"),
        ("graphs", "Графы"),
        ("binary_search", "Бинарный поиск"),
        ("greedy", "Жадные алгоритмы"),
        ("data_structures", "Структуры данных"),
        ("strings", "Строки"),
        ("math", "Математика и теория чисел"),
    ]

    title = models.CharField("Название задачи", max_length=200)
    slug = models.SlugField("Слаг", unique=True)
    topic = models.CharField("Тема", max_length=50, choices=TOPIC_CHOICES, default="dp")
    difficulty = models.CharField("Сложность", max_length=20, choices=DIFFICULTY_CHOICES, default="easy")
    statement = models.TextField("Условие задачи")
    input_format = models.TextField("Формат входных данных")
    output_format = models.TextField("Формат выходных данных")
    notes = models.TextField("Примечания / разбор", blank=True)
    time_limit = models.FloatField("Лимит времени (сек)", default=2.0)
    memory_limit_kb = models.IntegerField("Лимит памяти (КБ)", default=128000)
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Задача"
        verbose_name_plural = "Задачи"
        ordering = ["id"]

    def __str__(self):
        return f"{self.title} ({self.get_difficulty_display()})"


class TestCase(models.Model):
    problem = models.ForeignKey(
        Problem,
        on_delete=models.CASCADE,
        related_name="test_cases",
        verbose_name="Задача",
    )
    order = models.PositiveIntegerField("Номер теста", default=1)
    input_data = models.TextField("Входные данные (stdin)")
    expected_output = models.TextField("Ожидаемый вывод (stdout)")
    is_sample = models.BooleanField("Пример в условии", default=False)

    class Meta:
        verbose_name = "Тест"
        verbose_name_plural = "Тесты"
        ordering = ["order", "id"]

    def __str__(self):
        kind = "Пример" if self.is_sample else "Скрытый"
        return f"{self.problem.title} — тест #{self.order} ({kind})"


class Submission(models.Model):
    STATUS_CHOICES = [
        ("AC", "Accepted"),
        ("WA", "Wrong Answer"),
        ("TLE", "Time Limit Exceeded"),
        ("CE", "Compilation Error"),
        ("RE", "Runtime Error"),
        ("ERR", "System Error"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="submissions",
        verbose_name="Пользователь",
        null=True,
        blank=True,
    )
    problem = models.ForeignKey(
        Problem,
        on_delete=models.CASCADE,
        related_name="submissions",
        verbose_name="Задача",
    )
    language_key = models.CharField("Язык", max_length=30)
    source_code = models.TextField("Исходный код")
    verdict = models.CharField("Вердикт", max_length=10, choices=STATUS_CHOICES, default="ERR")
    passed_tests = models.PositiveIntegerField("Пройдено тестов", default=0)
    total_tests = models.PositiveIntegerField("Всего тестов", default=0)
    exec_time = models.CharField("Время (сек)", max_length=32, blank=True)
    memory_kb = models.IntegerField("Память (КБ)", null=True, blank=True)
    details = models.TextField("Детали / ошибки", blank=True)
    created_at = models.DateTimeField("Отправлено", auto_now_add=True)

    class Meta:
        verbose_name = "Попытка"
        verbose_name_plural = "Попытки"
        ordering = ["-created_at"]

    def __str__(self):
        who = self.user.username if self.user else "Гость"
        return f"{who} — {self.problem.title}: {self.verdict} ({self.passed_tests}/{self.total_tests})"