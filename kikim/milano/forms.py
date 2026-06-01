from django import forms
from .models import Tovar

class TovarForm(forms.ModelForm):
    class Meta:
        model = Tovar
        fields = ['name','category','description', 'proizvoditel','postavshik','price','edinica','kolvo','discount', 'photo']
        widgets = {
            'category': forms.Select(),
            'description': forms.Textarea(attrs={'rows': 4}),
            'proizvoditel': forms.Select(),
            'postavshik': forms.Select(),
            'photo': forms.TextInput(attrs={'placeholder': 'имя_файла.jpg'})
        }

        labels = {
            'name': 'Название'
        }

