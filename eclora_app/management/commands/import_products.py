import json
from django.core.management.base import BaseCommand
from eclora_app.models import Product, Category
from pathlib import Path

class Command(BaseCommand):
    help = 'Import products from JSON'

    def handle(self, *args, **kwargs):
        # Adjust path to your actual JSON location
        base_dir = Path(__file__).resolve().parent.parent.parent.parent
        json_path = base_dir / 'eclora_project' / 'data' / 'products.json'

        with open(json_path, 'r') as file:
            products = json.load(file)

        for item in products:
            category_name = item.get('Category', 'Uncategorized')
            category, _ = Category.objects.get_or_create(Name=category_name)

            product, created = Product.objects.get_or_create(
                Name=item['name'],
                defaults={
                    'price': float(item['price']),
                    'Category': category,
                    'Description': item.get('Description', ''),
                    'image': item.get('image', 'uploads/product/placeholder.jpg')  # you can change this
                }
            )

            if created:
                self.stdout.write(self.style.SUCCESS(f"Added: {product.Name}"))
            else:
                self.stdout.write(self.style.WARNING(f"Skipped (exists): {product.Name}"))
