from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth import login, logout, authenticate
from django.db import IntegrityError
from django.db.models import Sum
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Money, Movement
from .forms import MoneyForm, MovementForm

# Create your views here.
def index(request):
    return render(request, 'index.html')

def signup(request):
    context = {'form':UserCreationForm}
    if request.method == 'GET':
        return render(request, 'signup.html', context)
    else:
        
            if request.POST['password1'] == request.POST['password2']:
                try:
                    user = User.objects.create_user(username=request.POST['username'], password=request.POST['password2'])
                    user.save()
                    login(request, user)
                    return redirect('opening_balance')
                except IntegrityError:
                    context['error_user'] = "The username already exists"
                    return render(request, 'signup.html', context)
            else:
                context['error_passw'] = "The passwords do not match"
                return render(request, 'signup.html', context)

def signout(request):
    logout(request)
    return redirect('index')

def signin(request):
    context = {'form':AuthenticationForm}
    if request.method == 'GET':
        return render(request, 'login.html', context)
    else:
        user = authenticate(username=request.POST['username'], password=request.POST['password'])
        if user is not None:
            login(request, user)
            if Money.objects.filter(owner=user).exists():
                return redirect('finance')
            return redirect('opening_balance')
        else:
            context['error'] = "The username or password is incorrect"
            return render(request, 'login.html', context)
    
@login_required
def finance(request):
    money = Money.objects.filter(owner=request.user).first()
    if money is None:
        return redirect('opening_balance')

    movements = Movement.objects.filter(money=money)
    income_total = (
        movements.filter(movement_type=Movement.Type.INCOME).aggregate(
            total=Sum("amount")
        )["total"]
        or Decimal("0.00")
    )
    expense_total = (
        movements.filter(movement_type=Movement.Type.EXPENSE).aggregate(
            total=Sum("amount")
        )["total"]
        or Decimal("0.00")
    )
    current_balance = money.amount + income_total - expense_total

    context = {
        "money": money,
        "current_balance": current_balance,
        "recent_movements": movements[:10],
    }
    return render(request, "finance.html", context)

@login_required
def opening_balance(request):
    if Money.objects.filter(owner=request.user).exists():
        return redirect('finance')

    if request.method == 'POST':
        form = MoneyForm(request.POST)
        if form.is_valid():
            opening_money = form.save(commit=False)
            opening_money.owner = request.user
            opening_money.save()
            return redirect('finance')
    else:
        form = MoneyForm()

    return render(request, 'opening_form.html', {'form': form})

@login_required
def add_movement(request):
    money = Money.objects.filter(owner=request.user).first()
    if money is None:
        return redirect('opening_balance')

    if request.method == 'POST':
        form = MovementForm(request.POST)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.money = money
            movement.save()
            return redirect('finance')
    else:
        form = MovementForm()

    return render(request, 'movement_form.html', {'form': form})

@login_required
def movement_list(request):
    money = Money.objects.filter(owner=request.user).first()
    if money is None:
        return redirect('opening_balance')

    movements = Movement.objects.filter(money=money).order_by('-created_at')

    context = {
        "movements": movements,
    }
    return render(request, "movement_list.html", context)


@login_required
def movement_detail(request, movement_id):
    movement = get_object_or_404(
        Movement,
        pk=movement_id,
        money__owner=request.user,
    )
    return render(request, "movement_detail.html", {"movement": movement})

@login_required
def update_movement(request, movement_id):
    movement = get_object_or_404(
        Movement,
        pk=movement_id,
        money__owner=request.user,
    )
    if request.method == 'POST':
        form = MovementForm(request.POST, instance=movement)
        if form.is_valid():
            form.save()
            return redirect('movement_detail', movement_id=movement.id)
    else:
        form = MovementForm(instance=movement)

    return render(request, 'update_movement.html', {'form': form, 'movement': movement})

@login_required
@require_POST
def delete_movement(request, movement_id):
    movement = get_object_or_404(
        Movement,
        pk=movement_id,
        money__owner=request.user,
    )
    movement.delete()
    return redirect('movement_list')
    



            
        
                
            
            
            
            
            
            
        
        