from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Sum
from datetime import date
from dateutil.relativedelta import relativedelta

from .models import Expense, Category

# Number of expenses per page
PER_PAGE = 8


# ----------------------------------------------------
# INDEX
# ----------------------------------------------------
def index(request):
    if request.user.is_authenticated:
        return redirect('expenses:expense_list')
    return render(request, 'index.html')


# ----------------------------------------------------
# AUTH — LOGIN / SIGNUP / LOGOUT
# ----------------------------------------------------
def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if username and password:
            user = User.objects.create_user(username=username, password=password)
            login(request, user)
            return redirect('expenses:expense_list')

    return render(request, 'signup.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('expenses:expense_list')
        return render(request, 'login.html', {'error': 'Invalid username or password'})

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('expenses:index')


# ----------------------------------------------------
# EXPENSE LIST + PAGINATION + FILTERS
# ----------------------------------------------------
@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user).order_by('-date')

    # Filtering
    category = request.GET.get('category')
    month = request.GET.get('month')

    if category:
        expenses = expenses.filter(category__id=category)

    if month:
        try:
            year, mon = month.split('-')
            expenses = expenses.filter(date__year=int(year), date__month=int(mon))
        except:
            pass

    # Total calculation
    total = expenses.aggregate(total=Sum('amount'))['total'] or 0

    # Dropdown categories
    categories = Category.objects.all()

    # Pagination
    paginator = Paginator(expenses, PER_PAGE)
    page_number = request.GET.get('page')

    try:
        expenses_page = paginator.page(page_number)
    except PageNotAnInteger:
        expenses_page = paginator.page(1)
    except EmptyPage:
        expenses_page = paginator.page(paginator.num_pages)

    # Last 6 months summary
    today = date.today()
    summary = []
    for i in range(6):
        m = today - relativedelta(months=i)
        monthly_total = Expense.objects.filter(
            user=request.user,
            date__year=m.year,
            date__month=m.month
        ).aggregate(s=Sum('amount'))['s'] or 0

        summary.append({
            'month': m.strftime('%Y-%m'),
            'amount': monthly_total
        })

    context = {
        'expenses': expenses_page,
        'categories': categories,
        'total': total,
        'summary': summary,
        'paginator': paginator,
    }
    return render(request, 'expense_list.html', context)


# ----------------------------------------------------
# ADD EXPENSE
# ----------------------------------------------------
@login_required
def expense_create(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        amount = request.POST.get('amount')
        date_str = request.POST.get('date')
        category_id = request.POST.get('category')
        note = request.POST.get('note')

        category = Category.objects.filter(id=category_id).first() if category_id else None

        Expense.objects.create(
            user=request.user,
            title=title,
            amount=amount,
            date=date_str,
            category=category,
            note=note
        )

        return redirect('expenses:expense_list')

    categories = Category.objects.all()
    return render(request, 'expense_form.html', {
        'categories': categories,
        'action': 'Add',
    })


# ----------------------------------------------------
# EDIT EXPENSE
# ----------------------------------------------------
@login_required
def expense_edit(request, pk):
    exp = get_object_or_404(Expense, pk=pk, user=request.user)

    if request.method == 'POST':
        exp.title = request.POST.get('title')
        exp.amount = request.POST.get('amount')
        exp.date = request.POST.get('date')

        category_id = request.POST.get('category')
        exp.category = Category.objects.filter(id=category_id).first() if category_id else None

        exp.note = request.POST.get('note')
        exp.save()

        return redirect('expenses:expense_list')

    categories = Category.objects.all()

    return render(request, 'expense_form.html', {
        'expense': exp,
        'categories': categories,
        'action': 'Edit',
    })


# ----------------------------------------------------
# DELETE EXPENSE
# ----------------------------------------------------
@login_required
def expense_delete(request, pk):
    exp = get_object_or_404(Expense, pk=pk, user=request.user)

    if request.method == 'POST':
        exp.delete()
        return redirect('expenses:expense_list')

    return render(request, 'expense_confirm_delete.html', {'expense': exp})


# ----------------------------------------------------
# CATEGORY LIST
# ----------------------------------------------------
@login_required
def category_list(request):
    categories = Category.objects.all().order_by('name')
    return render(request, 'category_list.html', {'categories': categories})


# ----------------------------------------------------
# ADD CATEGORY
# ----------------------------------------------------
@login_required
def category_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            Category.objects.create(name=name)
            return redirect('expenses:category_list')

    return render(request, 'category_form.html', {'action': 'Add'})


# ----------------------------------------------------
# EDIT CATEGORY
# ----------------------------------------------------
@login_required
def category_edit(request, pk):
    cat = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            cat.name = name
            cat.save()
            return redirect('expenses:category_list')

    return render(request, 'category_form.html', {
        'category': cat,
        'action': 'Edit',
    })


# ----------------------------------------------------
# DELETE CATEGORY
# ----------------------------------------------------
@login_required
def category_delete(request, pk):
    cat = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        cat.delete()  # SET_NULL in Expense model ensures safety
        return redirect('expenses:category_list')

    return render(request, 'category_confirm_delete.html', {'category': cat})
