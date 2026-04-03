from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from .decorators import admin_required
from .models import Book, BorrowRecord
from .forms import (
    RegisterForm, BookForm,
    IssueBookForm, ContactForm, ProfileForm
)

def home(request):
    total_books = Book.objects.count()
    total_users = BorrowRecord.objects.values('user').distinct().count()
    issued_books = BorrowRecord.objects.filter(status='Issued').count()

    context = {
        'total_books': total_books,
        'total_users': total_users,
        'issued_books': issued_books,
    }
    return render(request, 'home.html', context)

def about(request):
    return render(request, 'about.html')

def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Message sent successfully.')
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful. Please login.')
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, 'Login successful.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'registration/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('home')

@login_required
def dashboard_router(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    return redirect('user_dashboard')

@login_required
def user_dashboard(request):
    records = BorrowRecord.objects.filter(user=request.user).order_by('-id')[:5]
    total_borrowed = BorrowRecord.objects.filter(user=request.user).count()
    current_books = BorrowRecord.objects.filter(user=request.user, status='Issued').count()

    context = {
        'records': records,
        'total_borrowed': total_borrowed,
        'current_books': current_books,
    }
    return render(request, 'user/dashboard.html', context)

@login_required
def books_list(request):
    query = request.GET.get('q', '')
    books = Book.objects.all().order_by('-id')

    if query:
        books = books.filter(
            Q(title__icontains=query) |
            Q(author__name__icontains=query) |
            Q(category__name__icontains=query)
        )

    paginator = Paginator(books, 6)
    page_number = request.GET.get('page')
    books_page = paginator.get_page(page_number)

    return render(request, 'user/books.html', {'books': books_page, 'query': query})

@login_required
def my_books(request):
    records = BorrowRecord.objects.filter(user=request.user).order_by('-id')
    return render(request, 'user/my_books.html', {'records': records})

@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'user/profile.html', {'form': form})

@login_required
@admin_required
def admin_dashboard(request):
    total_books = Book.objects.count()
    
    total_users = BorrowRecord.objects.values('user').distinct().count()
    issued_books = BorrowRecord.objects.filter(status='Issued').count()
    returned_books = BorrowRecord.objects.filter(status='Returned').count()

    recent_issues = BorrowRecord.objects.select_related('user', 'book').order_by('-id')[:5]

    context = {
        'total_books': total_books,
        
        'total_users': total_users,
        'issued_books': issued_books,
        'returned_books': returned_books,
        'recent_issues': recent_issues,
    }
    return render(request, 'adminpanel/dashboard.html', context)

@login_required
@admin_required
def manage_books(request):
    books = Book.objects.all().order_by('-id')
    return render(request, 'adminpanel/manage_books.html', {'books': books})

@login_required
@admin_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book added successfully.')
            return redirect('manage_books')
    else:
        form = BookForm()
    return render(request, 'adminpanel/add_book.html', {'form': form})

@login_required
@admin_required
def edit_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book updated successfully.')
            return redirect('manage_books')
    else:
        form = BookForm(instance=book)
    return render(request, 'adminpanel/edit_book.html', {'form': form, 'book': book})

@login_required
@admin_required
def delete_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    book.delete()
    messages.success(request, 'Book deleted successfully.')
    return redirect('manage_books')



@login_required
@admin_required
def issue_book(request):
    if request.method == 'POST':
        form = IssueBookForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            book = record.book

            if book.quantity > 0:
                book.quantity -= 1
                book.save()

                record.issue_date = timezone.now().date()
                record.status = 'Issued'
                record.save()

                messages.success(request, 'Book issued successfully.')
                return redirect('admin_dashboard')
            else:
                messages.error(request, 'Book is out of stock.')
    else:
        form = IssueBookForm()

    return render(request, 'adminpanel/issue_book.html', {'form': form})

@login_required
@admin_required
def return_book(request, pk):
    record = get_object_or_404(BorrowRecord, pk=pk)

    if record.status == 'Issued':
        record.return_date = timezone.now().date()
        record.status = 'Returned'
        record.calculate_fine()
        record.save()

        record.book.quantity += 1
        record.book.save()

        messages.success(request, 'Book returned successfully.')
    else:
        messages.info(request, 'This book is already returned.')

    return redirect('admin_dashboard')