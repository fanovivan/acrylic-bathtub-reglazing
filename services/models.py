from django.db import models


class Service(models.Model):
    """Дополнительные услуги (ремонт, герметизация и т.д.)."""

    name = models.CharField("Название", max_length=200)
    description = models.TextField("Описание", blank=True)
    price = models.DecimalField("Цена, ₽", max_digits=10, decimal_places=2)
    image = models.ImageField(
        "Изображение", upload_to="services/", blank=True, null=True
    )
    is_active = models.BooleanField("Активна", default=True)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"

    def __str__(self) -> str:
        return self.name


class BathtubSize(models.Model):
    """Размер ванны для расчёта стоимости покрытия."""

    name = models.CharField("Название", max_length=100)
    slug = models.SlugField("Код", unique=True)
    description = models.CharField("Описание", max_length=200, blank=True)
    base_price = models.DecimalField(
        "Базовая цена покрытия, ₽",
        max_digits=10,
        decimal_places=2,
        help_text="Цена при стандартном белом цвете",
    )
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Размер ванны"
        verbose_name_plural = "Размеры ванн"

    def __str__(self) -> str:
        return self.name


class AcrylicColor(models.Model):
    """Цвет акрилового покрытия."""

    name = models.CharField("Название", max_length=100)
    slug = models.SlugField("Код", unique=True)
    hex_code = models.CharField("Цвет (HEX)", max_length=7, default="#FFFFFF")
    price_modifier = models.DecimalField(
        "Доплата к базовой цене, ₽",
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="0 — без доплаты (стандартный цвет)",
    )
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Цвет акрила"
        verbose_name_plural = "Цвета акрила"

    def __str__(self) -> str:
        return self.name


class ReglazingPrice(models.Model):
    """Цена покрытия ванны для конкретной пары размер + цвет."""

    size = models.ForeignKey(
        BathtubSize,
        on_delete=models.CASCADE,
        related_name="prices",
        verbose_name="Размер ванны",
    )
    color = models.ForeignKey(
        AcrylicColor,
        on_delete=models.CASCADE,
        related_name="prices",
        verbose_name="Цвет акрила",
    )
    price = models.DecimalField("Цена, ₽", max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["size__order", "color__order"]
        unique_together = [("size", "color")]
        verbose_name = "Цена покрытия"
        verbose_name_plural = "Цены покрытия"

    def __str__(self) -> str:
        return f"{self.size} — {self.color}: {self.price} ₽"


class WorkExample(models.Model):
    """Примеры выполненных работ с фотографиями."""

    title = models.CharField("Заголовок", max_length=200)
    description = models.TextField("Описание", blank=True)
    image = models.ImageField("Фото", upload_to="examples/")
    size = models.ForeignKey(
        BathtubSize,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Размер ванны",
    )
    color = models.ForeignKey(
        AcrylicColor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Цвет акрила",
    )
    is_active = models.BooleanField("Показывать на сайте", default=True)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "-id"]
        verbose_name = "Пример работы"
        verbose_name_plural = "Примеры работ"

    def __str__(self) -> str:
        return self.title
