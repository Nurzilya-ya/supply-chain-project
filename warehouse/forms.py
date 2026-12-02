from django import forms
from .models import StockTransaction, Material, Warehouse
from django.db.models import F


class StockTransactionForm(forms.ModelForm):
    class Meta:
        model = StockTransaction
        fields = [
            'transaction_type',
            'warehouse',
            'destination_warehouse',
            'material',
            'quantity',
            'comment'
        ]
        widgets = {
            'transaction_type': forms.Select(attrs={'class': 'form-select'}),
            'warehouse': forms.Select(attrs={'class': 'form-select'}),
            'destination_warehouse': forms.Select(attrs={'class': 'form-select'}),
            'material': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.001',
                'min': '0.001'
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Причина списания или комментарий к перемещению'
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        self.fields['transaction_type'].choices = [
            ('transfer', 'Перемещение между складами'),
            ('write_off', 'Списание (порча, утиль)')
        ]

        self.fields['destination_warehouse'].required = False

        # Для кладовщика автоматически устанавливаем его склад
        if user and user.groups.filter(name='Warehouse Staff').exists():
            if user.warehouse:
                self.fields['warehouse'].queryset = Warehouse.objects.filter(
                    pk=user.warehouse.pk
                )
                self.fields['warehouse'].initial = user.warehouse.pk
                self.fields['warehouse'].disabled = True

                # Показываем только материалы, имеющиеся на его складе
                self.fields['material'].queryset = Material.objects.filter(
                    stocks__warehouse=user.warehouse,
                    stocks__quantity__gt=F('stocks__reserved_quantity')
                ).distinct()

            else:
                self.fields['warehouse'].queryset = Warehouse.objects.none()
                self.fields['material'].queryset = Material.objects.none()


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ['name', 'code', 'category', 'unit', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: FLT-002'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'unit': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }