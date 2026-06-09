import io
from decimal import Decimal

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFont

from services.models import (
    AcrylicColor,
    BathtubSize,
    ReglazingPrice,
    Service,
    WorkExample,
)


def _make_placeholder_image(
    text: str, bg_color: str, width: int = 800, height: int = 500
):
    """Создаёт простое изображение-заглушку с подписью."""
    hex_color = bg_color.lstrip("#")
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    img = Image.new("RGB", (width, height), color=(r, g, b))
    draw = ImageDraw.Draw(img)

    text_color = (30, 30, 30) if (r + g + b) > 380 else (240, 240, 240)
    draw.rectangle([(40, 40), (width - 40, height - 40)], outline=text_color, width=3)

    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except OSError:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((width - tw) // 2, (height - th) // 2), text, fill=text_color, font=font)

    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=85)
    buffer.seek(0)
    return ContentFile(buffer.read(), name=f"{text[:30].replace(' ', '_')}.jpg")


class Command(BaseCommand):
    help = "Заполняет базу данных примерами услуг, цен и изображений"

    def handle(self, *args, **options):
        if Service.objects.exists():
            self.stdout.write(self.style.WARNING("База уже содержит данные. Пропуск."))
            return

        sizes_data = [
            ("До 150 см", "small", "Компактные ванны", Decimal("4500")),
            ("150–170 см", "medium", "Стандартные ванны", Decimal("5500")),
            ("Более 170 см", "large", "Большие и угловые ванны", Decimal("7000")),
        ]
        sizes = {}
        for name, slug, desc, price in sizes_data:
            sizes[slug] = BathtubSize.objects.create(
                name=name, slug=slug, description=desc, base_price=price
            )

        colors_data = [
            ("Белый", "white", "#F5F5F5", Decimal("0")),
            ("Слоновая кость", "ivory", "#FFFFF0", Decimal("300")),
            ("Бежевый", "beige", "#F5DEB3", Decimal("500")),
            ("Голубой", "blue", "#87CEEB", Decimal("700")),
            ("Серый", "gray", "#B0B0B0", Decimal("600")),
        ]
        colors = {}
        for name, slug, hex_code, modifier in colors_data:
            colors[slug] = AcrylicColor.objects.create(
                name=name, slug=slug, hex_code=hex_code, price_modifier=modifier
            )

        for size in sizes.values():
            for color in colors.values():
                ReglazingPrice.objects.create(
                    size=size,
                    color=color,
                    price=size.base_price + color.price_modifier,
                )

        services_data = [
            (
                "Покрытие ванны акрилом",
                "Восстановление поверхности ванны жидким акрилом. "
                "Гладкое покрытие, устойчивое к влаге и бытовой химии.",
                Decimal("5500"),
                "#E8F4FC",
            ),
            (
                "Ремонт сколов и трещин",
                "Локальный ремонт повреждений эмали перед нанесением покрытия.",
                Decimal("1200"),
                "#FFF3E0",
            ),
            (
                "Замена сифона",
                "Демонтаж старого и установка нового сифона с герметизацией.",
                Decimal("1500"),
                "#E8F5E9",
            ),
            (
                "Герметизация борта",
                "Обработка стыка ванны и стены силиконовым герметиком.",
                Decimal("800"),
                "#F3E5F5",
            ),
            (
                "Антискользящее покрытие",
                "Нанесение нескользящего слоя на дно ванны.",
                Decimal("900"),
                "#ECEFF1",
            ),
        ]
        for i, (name, desc, price, bg) in enumerate(services_data):
            service = Service(
                name=name, description=desc, price=price, order=i + 1, is_active=True
            )
            service.image.save(
                f"service_{i + 1}.jpg",
                _make_placeholder_image(name, bg),
                save=True,
            )

        examples_data = [
            ("Ванна 160 см, белый акрил", "small", "white", "#F5F5F5"),
            ("Угловая ванна 175 см, бежевый", "large", "beige", "#F5DEB3"),
            ("Ванна 150 см, голубой акрил", "medium", "blue", "#87CEEB"),
            ("Ремонт сколов + покрытие", "medium", "ivory", "#FFFFF0"),
        ]
        for i, (title, size_slug, color_slug, bg) in enumerate(examples_data):
            example = WorkExample(
                title=title,
                description=f"Пример работы: {title.lower()}.",
                size=sizes[size_slug],
                color=colors[color_slug],
                order=i + 1,
                is_active=True,
            )
            example.image.save(
                f"example_{i + 1}.jpg",
                _make_placeholder_image(title, bg),
                save=True,
            )

        self.stdout.write(
            self.style.SUCCESS("База данных успешно заполнена примерами.")
        )
