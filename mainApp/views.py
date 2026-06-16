from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from .models import Book, Cart, CartItem, Category, Coupon, CartCoupon, Review, Ticket, TicketReply, DigitalPurchase
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
import json

from .models import Book, Cart, CartItem, Category, Coupon, CartCoupon, Review, Ticket, TicketReply
from .forms import BookForm, UserRegisterForm, UserLoginForm
from django.utils import timezone


# ========== صفحه اصلی با جستجو و فیلتر ==========
def index(request):
    books = Book.objects.all()
    
    # جستجو
    search_query = request.GET.get('search', '')
    if search_query:
        books = books.filter(
            Q(title__icontains=search_query) |
            Q(author__icontains=search_query)
        )
    
    # فیلتر بر اساس دسته‌بندی
    category_id = request.GET.get('category', '')
    if category_id:
        books = books.filter(category_id=category_id)
    
    # فیلتر بر اساس محدوده قیمت
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    if min_price:
        books = books.filter(price__gte=min_price)
    if max_price:
        books = books.filter(price__lte=max_price)
    
    # مرتب‌سازی
    sort_by = request.GET.get('sort', '')
    if sort_by == 'price_asc':
        books = books.order_by('price')
    elif sort_by == 'price_desc':
        books = books.order_by('-price')
    elif sort_by == 'title_asc':
        books = books.order_by('title')
    else:
        books = books.order_by('-id')
    
    categories = Category.objects.all()
    
    context = {
        'books': books,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_id,
        'min_price': min_price,
        'max_price': max_price,
        'sort_by': sort_by,
    }
    return render(request, 'mainApp/index.html', context)


def about(request):
    return render(request, 'mainApp/about.html')


def contact(request):
    return render(request, 'mainApp/contact.html')


# ========== جزئیات کتاب ==========
def book_detail(request, id):
    book = get_object_or_404(Book, id=id)
    return render(request, 'mainApp/book_detail.html', {'book': book})


# ========== مدیریت کتاب (ادمین) ==========
def addBook(request):
    form = BookForm()
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('index')
    return render(request, 'mainApp/addCategory.html', {'form': form})


def deleteBook(request, id):
    book = get_object_or_404(Book, id=id)
    book.delete()
    return redirect('index')


def updateBook(request, id):
    book = get_object_or_404(Book, id=id)
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            return redirect('index')
    else:
        form = BookForm(instance=book)
    return render(request, 'mainApp/updateCategory.html', {'form': form, 'book': book})


# ========== سبد خرید ==========
@login_required
def add_to_cart(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, book=book)
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    return redirect('view_cart')


@login_required
def view_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'mainApp/cart.html', {'cart': cart})


@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    return redirect('view_cart')


@login_required
def update_cart_item(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()
    return redirect('view_cart')


# ========== ثبت‌نام و ورود ==========
def register_view(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('/')
    else:
        form = UserRegisterForm()
    return render(request, 'mainApp/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('/')
            else:
                form.add_error(None, 'نام کاربری یا رمز عبور اشتباه است')
    else:
        form = UserLoginForm()
    return render(request, 'mainApp/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('/')

from django.contrib.auth.decorators import login_required

@login_required
def seller_dashboard(request):
    # فقط فروشنده و ادمین دسترسی داشته باشن
    if request.user.role != 'seller' and request.user.role != 'admin':
        return redirect('/')
    
    books = Book.objects.filter(seller=request.user)
    return render(request, 'mainApp/seller_dashboard.html', {'books': books})

from .forms import BookForm

@login_required
def add_book_by_seller(request):
    if request.user.role != 'seller' and request.user.role != 'admin':
        return redirect('/')
    
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.seller = request.user
            book.save()
            return redirect('seller_dashboard')
    else:
        form = BookForm()
    
    return render(request, 'mainApp/add_book_seller.html', {'form': form})

from .models import Review

@login_required
def add_review(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    
    if request.method == 'POST':
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '')
        
        review, created = Review.objects.get_or_create(
            book=book,
            user=request.user,
            defaults={'rating': rating, 'comment': comment}
        )
        
        if not created:
            review.rating = rating
            review.comment = comment
            review.save()
        
        return redirect('book_detail', id=book_id)
    
    return redirect('book_detail', id=book_id)

# ========== تیکت پشتیبانی ==========
from .models import Ticket, TicketReply

@login_required
def ticket_list(request):
    tickets = Ticket.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'mainApp/ticket_list.html', {'tickets': tickets})

@login_required
def ticket_create(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        message = request.POST.get('message')
        Ticket.objects.create(
            user=request.user,
            title=title,
            message=message
        )
        return redirect('ticket_list')
    return render(request, 'mainApp/ticket_create.html')

@login_required
def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    if ticket.user != request.user and request.user.role != 'admin':
        return redirect('ticket_list')
    
    if request.method == 'POST' and request.user.role == 'admin':
        message = request.POST.get('message')
        if message:
            TicketReply.objects.create(
                ticket=ticket,
                user=request.user,
                message=message
            )
            ticket.status = 'answered'
            ticket.save()
        return redirect('ticket_detail', ticket_id=ticket_id)
    
    return render(request, 'mainApp/ticket_detail.html', {'ticket': ticket})

# ========== کد تخفیف ==========
@login_required
def apply_coupon(request):
    if request.method == 'POST':
        code = request.POST.get('coupon_code', '').strip()
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        try:
            coupon = Coupon.objects.get(code=code, is_active=True)
            
            if not coupon.is_valid():
                messages.error(request, 'کد تخفیف منقضی شده یا نامعتبر است.')
            elif coupon.min_cart_amount > cart.get_total_price():
                messages.error(request, f'حداقل مبلغ سبد خرید برای این کد {coupon.min_cart_amount} تومان است.')
            else:
                CartCoupon.objects.filter(cart=cart).delete()
                CartCoupon.objects.create(cart=cart, coupon=coupon)
                messages.success(request, f'کد تخفیف {code} با موفقیت اعمال شد.')
        except Coupon.DoesNotExist:
            messages.error(request, 'کد تخفیف نامعتبر است.')
    
    return redirect('view_cart')

@login_required
def remove_coupon(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    CartCoupon.objects.filter(cart=cart).delete()
    messages.success(request, 'کد تخفیف با موفقیت حذف شد.')
    return redirect('view_cart')

# ========== پرداخت و تسویه حساب (شبیه‌سازی شده) ==========
import time
from .models import Order, OrderItem

@login_required
def create_order(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    if cart.items.count() == 0:
        messages.error(request, 'سبد خرید شما خالی است.')
        return redirect('view_cart')
    
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        address = request.POST.get('address')
        phone = request.POST.get('phone')
        postal_code = request.POST.get('postal_code')
        
        # محاسبه مبالغ
        total = cart.get_total_price()
        discount = cart.get_coupon_discount()
        final = cart.get_final_price()
        
        # ایجاد سفارش
        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            address=address,
            phone=phone,
            postal_code=postal_code,
            total_amount=total,
            discount_amount=discount,
            final_amount=final,
            status='pending'
        )
        
        # اضافه کردن آیتم‌های سفارش
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                book=item.book,
                quantity=item.quantity,
                price=item.book.price
            )
        
        # ذخیره order_id در سشن
        request.session['order_id'] = order.id
        
        # نمایش صفحه شبیه‌سازی پرداخت
        return render(request, 'mainApp/simulate_payment.html', {'order': order})
    
    return render(request, 'mainApp/checkout.html', {'cart': cart})


@login_required
def simulate_payment(request):
    if request.method == 'POST':
        order_id = request.session.get('order_id')
        if not order_id:
            messages.error(request, 'اطلاعات سفارش یافت نشد.')
            return redirect('view_cart')
        
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            messages.error(request, 'سفارش یافت نشد.')
            return redirect('view_cart')
        
        payment_status = request.POST.get('payment_status')
        
        if payment_status == 'success':
            # پرداخت موفق
            order.status = 'paid'
            order.tracking_code = f"SIM_{order.id}_{int(time.time())}"
            order.commission = order.calculate_commission()  # محاسبه کارمزد
            order.save()
            
            # کاهش موجودی کتاب‌های فیزیکی
            for item in order.items.all():
                if item.book.book_type in ['physical', 'both']:
                    if item.book.stock >= item.quantity:
                        item.book.stock -= item.quantity
                        item.book.save()
            
            # ثبت خرید الکترونیکی برای کتاب‌های دیجیتال
            from .models import DigitalPurchase
            for item in order.items.all():
                if item.book.book_type in ['digital', 'both']:
                    DigitalPurchase.objects.get_or_create(
                        user=order.user,
                        book=item.book,
                        defaults={
                            'purchase_date': timezone.now(),
                            'download_count': 0
                        }
                    )
            
            # خالی کردن سبد خرید
            cart, created = Cart.objects.get_or_create(user=request.user)
            cart.items.all().delete()
            
            # حذف کد تخفیف
            if hasattr(cart, 'applied_coupon'):
                cart.applied_coupon.delete()
            
            messages.success(request, f'پرداخت با موفقیت انجام شد. کد پیگیری: {order.tracking_code}')
            return redirect('order_detail', order_id=order.id)
        else:
            order.status = 'failed'
            order.save()
            messages.error(request, 'پرداخت ناموفق بود. لطفاً مجدداً تلاش کنید.')
            return redirect('view_cart')
    
    return redirect('view_cart')
@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'mainApp/order_detail.html', {'order': order})

def test_home(request):
    return HttpResponse("این صفحه اصلی است - تست")

# ========== کتابخانه شخصی و دانلود کتاب الکترونیکی ==========
@login_required
def my_library(request):
    purchases = DigitalPurchase.objects.filter(user=request.user).select_related('book')
    return render(request, 'mainApp/my_library.html', {'purchases': purchases})


@login_required
def download_digital_book(request, purchase_id):
    purchase = get_object_or_404(DigitalPurchase, id=purchase_id, user=request.user)
    
    if not purchase.can_download():
        messages.error(request, f'شما به حداکثر تعداد مجاز دانلود ({purchase.book.max_download_limit} بار) رسیده‌اید.')
        return redirect('my_library')
    
    if not purchase.book.digital_file or not purchase.book.digital_file.path:
        messages.error(request, 'فایل کتاب یافت نشد. لطفاً با پشتیبانی تماس بگیرید.')
        return redirect('my_library')
    
    # افزایش تعداد دانلود
    purchase.increment_download()
    
    # ارسال فایل
    file_path = purchase.book.digital_file.path
    file_name = f"{purchase.book.title}.{purchase.book.file_format or 'pdf'}"
    
    with open(file_path, 'rb') as f:
        response = HttpResponse(f.read(), content_type='application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{file_name}"'
        return response

# ========== درخواست تسویه حساب فروشنده ==========
from .models import WithdrawalRequest

@login_required
def withdrawal_request_list(request):
    if request.user.role != 'seller' and request.user.role != 'admin':
        return redirect('/')
    
    requests = WithdrawalRequest.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'mainApp/withdrawal_list.html', {'requests': requests})


@login_required
def withdrawal_request_create(request):
    if request.user.role != 'seller' and request.user.role != 'admin':
        return redirect('/')
    
    # محاسبه مبلغ قابل تسویه
    seller_books = Book.objects.filter(seller=request.user)
    orders = Order.objects.filter(
        items__book__in=seller_books,
        status='paid'
    ).distinct()
    
    total_sales = sum(order.final_amount for order in orders)
    total_commission = sum(order.commission for order in orders)
    available_balance = total_sales - total_commission
    
    # محاسبه مبلغ درخواست‌های قبلی
    pending_requests = WithdrawalRequest.objects.filter(
        user=request.user,
        status__in=['pending', 'approved']
    )
    pending_amount = sum(req.amount for req in pending_requests)
    available_for_withdraw = available_balance - pending_amount
    
    if request.method == 'POST':
        amount = int(request.POST.get('amount', 0))
        bank_account = request.POST.get('bank_account', '')
        
        if amount <= 0:
            messages.error(request, 'مبلغ باید بیشتر از صفر باشد.')
        elif amount > available_for_withdraw:
            messages.error(request, f'مبلغ درخواستی بیشتر از موجودی قابل تسویه است. موجودی: {available_for_withdraw} تومان')
        elif amount < 50000:
            messages.error(request, 'حداقل مبلغ قابل درخواست 50,000 تومان است.')
        else:
            WithdrawalRequest.objects.create(
                user=request.user,
                amount=amount,
                bank_account=bank_account,
                status='pending'
            )
            messages.success(request, 'درخواست تسویه حساب با موفقیت ثبت شد.')
            return redirect('withdrawal_request_list')
    
    context = {
        'available_balance': available_balance,
        'available_for_withdraw': available_for_withdraw,
        'pending_amount': pending_amount,
    }
    return render(request, 'mainApp/withdrawal_create.html', context)

# ========== گزارشات مالی فروشنده ==========
from django.db.models import Sum
from datetime import datetime, timedelta

@login_required
def seller_financial_report(request):
    if request.user.role != 'seller' and request.user.role != 'admin':
        return redirect('/')
    
    # کتاب‌های فروشنده
    seller_books = Book.objects.filter(seller=request.user)
    
    # سفارشات مربوط به کتاب‌های فروشنده
    orders = Order.objects.filter(
        items__book__in=seller_books,
        status='paid'
    ).distinct()
    
    # آمار کل
    total_sales = sum(order.final_amount for order in orders)
    total_commission = sum(order.commission for order in orders)
    total_net = total_sales - total_commission
    total_orders = orders.count()
    
    # فروش ماه جاری
    now = timezone.now()
    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    monthly_orders = orders.filter(created_at__gte=start_of_month)
    monthly_sales = sum(order.final_amount for order in monthly_orders)
    monthly_commission = sum(order.commission for order in monthly_orders)
    
    # فروش روزانه برای نمودار (آخرین 7 روز)
    daily_data = []
    for i in range(6, -1, -1):
        day = now.date() - timedelta(days=i)
        day_start = datetime.combine(day, datetime.min.time())
        day_end = datetime.combine(day, datetime.max.time())
        day_orders = orders.filter(created_at__gte=day_start, created_at__lte=day_end)
        daily_data.append({
            'date': day.strftime('%Y/%m/%d'),
            'sales': sum(order.final_amount for order in day_orders),
            'orders_count': day_orders.count()
        })
    
    context = {
        'total_sales': total_sales,
        'total_commission': total_commission,
        'total_net': total_net,
        'total_orders': total_orders,
        'monthly_sales': monthly_sales,
        'monthly_commission': monthly_commission,
        'daily_data': daily_data,
    }
    
    return render(request, 'mainApp/seller_financial_report.html', context)

# ========== پنل کاربری ==========
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm

@login_required
def user_profile(request):
    return render(request, 'mainApp/user_profile.html', {'user': request.user})


@login_required
def edit_profile(request):
    if request.method == 'POST':
        # دریافت اطلاعات جدید
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        
        # ذخیره در دیتابیس
        user = request.user
        user.first_name = first_name
        user.last_name = last_name
        user.email = email
        user.phone = phone
        user.address = address
        user.save()
        
        messages.success(request, 'اطلاعات پروفایل با موفقیت به‌روزرسانی شد.')
        return redirect('user_profile')
    
    return render(request, 'mainApp/edit_profile.html', {'user': request.user})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # جلوگیری از خارج شدن کاربر
            messages.success(request, 'رمز عبور با موفقیت تغییر کرد.')
            return redirect('user_profile')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = PasswordChangeForm(user=request.user)
    
    return render(request, 'mainApp/change_password.html', {'form': form})

@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'mainApp/order_list.html', {'orders': orders})

# ========== علاقه‌مندی‌ها (Wishlist) ==========
from .models import Wishlist

@login_required
def wishlist_add(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    wishlist_item, created = Wishlist.objects.get_or_create(
        user=request.user,
        book=book
    )
    
    if created:
        messages.success(request, f'کتاب "{book.title}" به علاقه‌مندی‌ها اضافه شد.')
    else:
        messages.info(request, f'کتاب "{book.title}" قبلاً در علاقه‌مندی‌ها موجود است.')
    
    return redirect('book_detail', id=book_id)


@login_required
def wishlist_remove(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    Wishlist.objects.filter(user=request.user, book=book).delete()
    messages.success(request, f'کتاب "{book.title}" از علاقه‌مندی‌ها حذف شد.')
    
    # اگر از صفحه علاقه‌مندی‌ها آمده، به همان صفحه برگرد
    next_url = request.GET.get('next', 'wishlist_list')
    return redirect(next_url)


@login_required
def wishlist_list(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('book')
    return render(request, 'mainApp/wishlist_list.html', {'wishlist_items': wishlist_items})
