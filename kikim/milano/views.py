from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from .models import Tovar, Postavshik
from django.db.models import Q
from .forms import TovarForm
from django.contrib.auth.decorators import user_passes_test

def is_admin(user):
    if not user.is_authenticated:
        return False

    return user.groups.filter(name='administrators').exists()

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('list')
        return render(request, 'login.html', {'err': 'Неправильный логин или пароль'})
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


def list_view(request):
        sort = request.GET.get('sort', 'kolvo')
        allowed = ['quantity_in_stock', '-kolvo']
        if sort not in allowed:
            sort = 'kolvo'

        tovary = Tovar.objects.all().order_by(sort)

        search_tovar = request.GET.get('search', '')
        if search_tovar:
            tovary = tovary.filter(
                Q(name__icontains=search_tovar) |
                Q(description__icontains=search_tovar) |
                Q(proizvoditel__name__icontains=search_tovar) |
                Q(category__name__icontains=search_tovar)
            )

        postavshiks = Postavshik.objects.all().order_by('name')

        postavshik_filter = request.GET.get('postavshik', '')
        if postavshik_filter:
            tovary = tovary.filter(postavshik_id=postavshik_filter)


    # Определяем роль через группы Django
        if request.user.is_authenticated:
            full_name = f"{request.user.first_name} {request.user.last_name}".strip()
            if not full_name:
                full_name = request.user.username

        # Проверяем группы
            if request.user.groups.filter(name='administrators').exists():
                role = 'admin'
            elif request.user.groups.filter(name='managers').exists():
                role = 'manager'
            else:
                role = 'client'
        else:
            role = 'guest'
            full_name = None

        show_filters = role in ['admin', 'manager']

        context = {
            'tovary': tovary,
            'role': role,
            'full_name': full_name,
            'search_tovar': search_tovar,
            'postavshiks': postavshiks,
            'sort': sort,
            'postavshik_filter': postavshik_filter,
            'show_filters': show_filters
        }

        return render(request, 'list.html', context)


@user_passes_test(is_admin)
def add_data(request):
    if request.method == 'POST':
        form = TovarForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('add')
    else:
        form = TovarForm()
    return render(request, 'add.html', {'form': form})

@user_passes_test(is_admin)
def edit_data(request, pk):
    tovar = get_object_or_404(Tovar, pk=pk)
    if request.method == 'POST':
        form = TovarForm(request.POST, instance=tovar)
        if form.is_valid():
            form.save()
            return redirect('list')
    else:
        form = TovarForm(instance=tovar)

    return render(request, 'edit.html', {'form': form, 'tovar': tovar})

@user_passes_test(is_admin)
def delete_data(request, tovar_id):
    product = get_object_or_404(Tovar, id=tovar_id)
    product.delete()
    return redirect('list')