from django.core.management.base import BaseCommand
from shop.models import Category, Product


class Command(BaseCommand):
    help = "Seed sample categories and products"

    def handle(self, *args, **options):
        cats = [
            ("عروسک پارچه‌ای", "cloth"),
            ("عروسک خرسی", "teddy"),
            ("عروسک فانتزی", "fancy"),
        ]
        for name, slug in cats:
            Category.objects.get_or_create(name=name, slug=slug)

        teddy = Category.objects.get(slug="teddy")
        fancy = Category.objects.get(slug="fancy")

        Product.objects.get_or_create(
            slug="teddy-small",
            defaults=dict(
                category=teddy,
                title="خرس کوچولو",
                description="خرس نرم و لطیف مناسب هدیه",
                price=250000,
            ),
        )
        Product.objects.get_or_create(
            slug="bunny-fancy",
            defaults=dict(
                category=fancy,
                title="خرگوش فانتزی",
                description="عروسک فانتزی با طراحی جذاب",
                price=320000,
            ),
        )
        self.stdout.write(self.style.SUCCESS("Sample data seeded."))

