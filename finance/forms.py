from django import forms
from django.forms import ModelForm
from django.utils import timezone
from .models import Money, Movement

class MoneyForm(ModelForm):
    class Meta:
        model = Money
        fields = ['amount']

class MovementForm(ModelForm):
    date = forms.DateField(
        required=False,
        initial=timezone.localdate,
        widget=forms.DateInput(attrs={'type': 'date'}),
    )

    class Meta:
        model = Movement
        fields = ['movement_type', 'amount', 'description', 'date']