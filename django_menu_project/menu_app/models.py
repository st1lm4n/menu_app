from django.db import models
from django.urls import reverse, NoReverseMatch


class MenuItem(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название пункта")
    url = models.CharField(max_length=200, blank=True, verbose_name="Прямой URL")
    named_url = models.CharField(
        max_length=100, blank=True, verbose_name="Именованный URL"
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
        verbose_name="Родительский пункт",
    )
    menu_name = models.CharField(max_length=50, verbose_name="Название меню")
    order = models.IntegerField(default=0, verbose_name="Порядок")

    class Meta:
        ordering = ["order", "name"]

    def get_url(self):
        """Возвращает URL пункта меню"""
        if self.named_url:
            try:
                return reverse(self.named_url)
            except NoReverseMatch:
                return self.url or "/"
        return self.url or "/"

    def __str__(self):
        return f"{self.name} ({self.menu_name})"
