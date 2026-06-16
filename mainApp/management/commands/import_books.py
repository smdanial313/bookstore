import json
from django.core.management.base import BaseCommand
from mainApp.models import Book, Category

class Command(BaseCommand):
    help = 'Import books from a JSON file'

    def add_arguments(self, parser):
        parser.add_argument('json_file', type=str, help='Path to the JSON file containing book data')

    def handle(self, *args, **kwargs):
        json_file_path = kwargs['json_file']
        
        try:
            with open(json_file_path, 'r', encoding='utf-8') as file:
                books_data = json.load(file)
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'File not found at {json_file_path}'))
            return
        except json.JSONDecodeError:
            self.stdout.write(self.style.ERROR('Invalid JSON format in the file.'))
            return

        books_to_create = []
        for item in books_data:
            # 1. پیدا کردن یا ساختن دسته‌بندی (Category)
            category_name = item.get('category_name')
            if category_name:
                category, _ = Category.objects.get_or_create(name=category_name)
            else:
                category = None
            
            # 2. درست کردن شیء کتاب
            book = Book(
                title=item['title'],
                author=item['author'],
                no_of_pages=item.get('no_of_pages', 0),
                price=item['price'],
                stock=item.get('stock', 0),
                category=category,
                book_type='physical' # اگر همه کتاب‌ها فیزیکی هستند. در غیر این صورت می‌توانی از فایل JSON بخوانی.
            )
            books_to_create.append(book)
        
        # 3. ذخیره یکجای همه کتاب‌ها در دیتابیس (خیلی سریع)
        Book.objects.bulk_create(books_to_create)
        
        self.stdout.write(self.style.SUCCESS(f'Successfully imported {len(books_to_create)} books.'))
