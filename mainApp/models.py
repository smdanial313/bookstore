from django.db import models
from django.shortcuts import reverse
from django.contrib.auth.models import AbstractUser
from category.models import Category

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('buyer', 'خریدار'),
        ('seller', 'فروشنده'),
        ('admin', 'ادمین'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='buyer')
    phone = models.CharField(max_length=11, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"


class Book(models.Model):
    BOOK_TYPES = (
        ('physical', 'فیزیکی'),
        ('digital', 'الکترونیکی'),
        ('both', 'هر دو'),
    )
    
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    no_of_pages = models.IntegerField(default=0)
    price = models.IntegerField()
    image = models.ImageField(upload_to='books/images')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, related_name='books')
    seller = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, blank=True, related_name='books')
    stock = models.PositiveIntegerField(default=0, help_text='تعداد موجودی کتاب فیزیکی')
    book_type = models.CharField(max_length=10, choices=BOOK_TYPES, default='physical')
    digital_file = models.FileField(upload_to='books/digital/', blank=True, null=True, help_text='فایل PDF یا EPUB')
    file_format = models.CharField(max_length=10, blank=True, null=True, help_text='PDF یا EPUB')
    download_count = models.IntegerField(default=0, help_text='تعداد دفعات دانلود شده')
    max_download_limit = models.IntegerField(default=5, help_text='حداکثر تعداد دفعات مجاز دانلود')
    
    def __str__(self):
        return f'{self.title}'
    
    def is_in_stock(self, quantity=1):
        return self.stock >= quantity
    
    def reduce_stock(self, quantity):
        if self.is_in_stock(quantity):
            self.stock -= quantity
            self.save()
            return True
        return False


class Cart(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart of {self.user.username}"

    def get_total_price(self):
        return sum(item.get_total_price() for item in self.items.all())

    def get_total_items(self):
        return sum(item.quantity for item in self.items.all())

    def get_coupon_discount(self):
        if hasattr(self, 'applied_coupon'):
            coupon = self.applied_coupon.coupon
            if coupon.is_valid():
                total = self.get_total_price()
                if coupon.discount_type == 'percent':
                    discount = total * coupon.discount_value / 100
                    if coupon.max_discount_amount > 0:
                        discount = min(discount, coupon.max_discount_amount)
                else:
                    discount = coupon.discount_value
                return min(discount, total)
        return 0

    def get_final_price(self):
        return self.get_total_price() - self.get_coupon_discount()


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.book.title}"

    def get_total_price(self):
        return self.book.price * self.quantity


class Review(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)], default=5)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['book', 'user']
    
    def __str__(self):
        return f"{self.user.username} - {self.book.title} - {self.rating}⭐"


class Ticket(models.Model):
    STATUS_CHOICES = (
        ('pending', 'در انتظار پاسخ'),
        ('answered', 'پاسخ داده شده'),
        ('closed', 'بسته شده'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='tickets')
    title = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} - {self.user.username} - {self.get_status_display()}"


class TicketReply(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='replies')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Reply to {self.ticket.title} by {self.user.username}"


class Coupon(models.Model):
    DISCOUNT_TYPES = (
        ('percent', 'درصدی'),
        ('fixed', 'مبلغ ثابت'),
    )
    
    code = models.CharField(max_length=50, unique=True)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPES, default='percent')
    discount_value = models.PositiveIntegerField(help_text='مقدار تخفیف (درصد یا مبلغ ثابت)')
    min_cart_amount = models.PositiveIntegerField(default=0, help_text='حداقل مبلغ سبد خرید')
    max_discount_amount = models.PositiveIntegerField(default=0, help_text='حداکثر مبلغ تخفیف (0 = نامحدود)')
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    usage_limit = models.PositiveIntegerField(default=1, help_text='تعداد دفعات قابل استفاده')
    used_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.code} - {self.discount_value}{'%' if self.discount_type == 'percent' else ' تومان'}"
    
    def is_valid(self):
        from django.utils import timezone
        now = timezone.now()
        return (self.is_active and 
                self.valid_from <= now <= self.valid_to and 
                self.used_count < self.usage_limit)


class CartCoupon(models.Model):
    cart = models.OneToOneField(Cart, on_delete=models.CASCADE, related_name='applied_coupon')
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE)
    applied_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.cart.user.username} - {self.coupon.code}"


class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'در انتظار پرداخت'),
        ('paid', 'پرداخت شده'),
        ('failed', 'پرداخت ناموفق'),
        ('delivered', 'تحویل داده شده'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='orders')
    full_name = models.CharField(max_length=200)
    address = models.TextField()
    phone = models.CharField(max_length=11)
    postal_code = models.CharField(max_length=10)
    total_amount = models.IntegerField()
    discount_amount = models.IntegerField(default=0)
    final_amount = models.IntegerField()
    commission = models.IntegerField(default=0, help_text='کارمزد کسر شده توسط سایت')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    tracking_code = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Order {self.id} - {self.user.username} - {self.status}"
    
    def calculate_commission(self):
        """محاسبه کارمزد 10 درصدی سایت"""
        return int(self.final_amount * 0.1)
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='orders')
    full_name = models.CharField(max_length=200)
    address = models.TextField()
    phone = models.CharField(max_length=11)
    postal_code = models.CharField(max_length=10)
    total_amount = models.IntegerField()
    discount_amount = models.IntegerField(default=0)
    final_amount = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    tracking_code = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Order {self.id} - {self.user.username} - {self.status}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.IntegerField()
    
    def __str__(self):
        return f"{self.quantity} x {self.book.title}"


class DigitalPurchase(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='digital_purchases')
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    purchase_date = models.DateTimeField(auto_now_add=True)
    download_count = models.IntegerField(default=0)
    last_download = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        unique_together = ['user', 'book']
    
    def __str__(self):
        return f"{self.user.username} - {self.book.title}"
    
    def can_download(self):
        return self.download_count < self.book.max_download_limit
    
    def increment_download(self):
        if self.can_download():
            from django.utils import timezone
            self.download_count += 1
            self.last_download = timezone.now()
            self.save()
            return True
        return False

class WithdrawalRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'در انتظار بررسی'),
        ('approved', 'تأیید شده'),
        ('rejected', 'رد شده'),
        ('paid', 'پرداخت شده'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='withdrawal_requests')
    amount = models.PositiveIntegerField()
    bank_account = models.CharField(max_length=50, help_text='شماره شبا یا کارت')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.amount} تومان - {self.get_status_display()}"

class Wishlist(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='wishlist')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='wishlisted_by')
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'book']  # هر کاربر فقط یک بار می‌تواند کتاب را به علاقه‌مندی اضافه کند
    
    def __str__(self):
        return f"{self.user.username} - {self.book.title}"