from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Comment


class LoginForm(forms.Form):
    username = forms.CharField(
        label = "Имя пользователя",
        max_length=150,
        widget=forms.TextInput(
            attrs={
                'class': 'form-input',
                'placeholder': 'Введите имя пользователя'
            }
        )
    )
    password = forms.CharField(
        label = 'Пароль',
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-input',
                'placeholder': 'Введите пароль'
            }
        )
    )



class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        label = "Почта",
        required=True,
        widget=forms.EmailInput(
            attrs={
                'class': 'form-input',
                'placeholder': 'Введите email'
            }
        )
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(
                attrs={
                    'class': 'form-input',
                    'placeholder': 'Введите имя пользователя'
                }
            )
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, *kwargs)
        self.fields['username'].label = "Имя пользователя"
        self.fields['password1'].label = "Пароль"
        self.fields['password2'].label = "Подтверждение пароля"
        self.fields['password1'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'Введите пароль'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'Подтвердите пароль'
        })



class ProfileEditForm(forms.ModelForm):
    email = forms.EmailField(
        label = "Почта",
        required=True,
        widget=forms.EmailInput(
            attrs={
                'class': 'form-input',
                'placeholder': 'Введите email'
            }
        )
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        label = {
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'email': 'Почта'
        }

        widgets = {
            'first_name': forms.TextInput(
                attrs = {
                    'class': 'form-input',
                    'placeholder': 'Введите имя'
                }
            ),
            'last_name': forms.TextInput(
                attrs = {
                    'class': 'form-input',
                    'placeholder': 'Введите фамилию'
                }
            ),
            'email': forms.EmailInput(
                attrs = {
                    'class': 'form-input',
                    'placeholder': 'Введите email'
                }
            )
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widget = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': "Напишите свой комментарий"
            })
        }
        labels = {
            'text': 'Комментарий'
        }