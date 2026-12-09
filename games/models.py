from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User


class Game(models.Model):
    GENRE_CHOICES = [
        ("dp", "Динаическое програмирование"),
        ("graph", "Теория графов"),
        ("sorts_and_ga", "Сортировки и жадные алгоритмы"), 
        ("dsearch", "бинарный поиск"),
        ("pref_sums", "Префексные суммы и два указателя"),
        ("math", "Математика и теория чисел")
    ]

    title = models.CharField("Название", max_length=200)
    description = models.TextField("Описание")
    genre = models.CharField("Жанр", max_length=50, choices=GENRE_CHOICES)
    preview_image = models.ImageField("Превью", upload_to="games/previews/", blank = True, null = True)
    video_url = models.URLField("Ссылка на видео", blank=True, null= True)
    system_requirements = models.TextField("Системные требования")
    release_date = models.DateField("Дата выхода")
    create_at = models.DateTimeField("Дата обновления", auto_now_add=True)

    class Meta:
        verbose_name = "Игра"
        verbose_name_plural = "Игры"
        ordering = ["-create_at"]
    
    def __str__(self):
        return self.title
        
    def get_absolute_url(self):
        return reverse("game_detail", kwargs = {"pk": self.pk})



class Screenshot(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="screenshots", verbose_name="Игра")
    image = models.ImageField("Изображение", upload_to = "games/screenshot/")
    caption = models.CharField("Подпись", max_length=200, blank=True)
    create_at = models.DateTimeField("Дата обновления", auto_now_add=True)

    class Meta:
        verbose_name = "Скриншот"
        verbose_name_plural = "Скриншоты"
        ordering = ['create_at']
    
    def __str__(self):
        return f"Скриншот для {self.game.title}"
    

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="favorites", verbose_name="Пользователь")
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="favorited_by", verbose_name="Игра")
    created_at = models.DateTimeField("Дата добавления", auto_now_add=True)

    class Meta:
        verbose_name = "Избранное"
        verbose_name_plural = "Избранное"
        unique_together = ('user', 'game')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.game.title}"
    
class Comment(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="comments", verbose_name="Игра")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comments", verbose_name="Пользователь")
    text = models.TextField("Текст комментария", max_length=1000)
    created_at = models.DateTimeField("Дата создания", auto_now_add = True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)

    class Meta:
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.game.title}"
    
class Rating(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ratings", verbose_name="Пользователь")
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="ratings", verbose_name="Игра")
    score = models.IntegerField("Оценка", choices=[(i, i) for i in range(1, 6)])
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)

    class Meta:
        verbose_name = "Рейтинг"
        verbose_name_plural = "Рейтинги"
        unique_together = ('user', 'game')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.game.title}: {self.score}★"
    
class CommentLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comment_likes", verbose_name="Пользователь")
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name="likes", verbose_name="Комментарий")
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    
    class Meta:
        verbose_name = "Лайк комментария"
        verbose_name_plural = "Лайк комментариев"
        unique_together = ('user', 'comment')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} лайкнул комментарий {self.comment.id}"