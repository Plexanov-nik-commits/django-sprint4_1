from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Post
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from .models import Comment

User = get_user_model()


class CustomRegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError(
                'Пользователь с таким именем уже зарегистрирован.'
            )
        return username


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        exclude = ('author',)
        widgets = {
            'pub_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['pub_date'].required = False

    def clean(self):
        cleaned_data = super().clean()
        pub_date = cleaned_data.get('pub_date')
        current_time = timezone.now()
        if not self.instance.pk and not pub_date:
            cleaned_data['pub_date'] = current_time
            return cleaned_data
        if self.instance.pk:
            if 'pub_date' not in self.changed_data:
                cleaned_data['pub_date'] = self.instance.pub_date
                return cleaned_data
            if 'pub_date' in self.changed_data and pub_date is not None:
                pub_date_minutes = pub_date.replace(second=0, microsecond=0)
                current_time_minutes = current_time.replace(
                    second=0,
                    microsecond=0
                )
                if pub_date_minutes >= current_time_minutes:
                    return cleaned_data
        if pub_date:
            time_difference = current_time - pub_date
            if time_difference.total_seconds() > 60:
                self.add_error(
                    'pub_date',
                    'Нельзя установить дату публикации в прошлом. Выберите '
                    'будущее время, оставьте поле прежним или сотрите '
                    'его для установки текущего времени.'
                )
        return cleaned_data


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3}),
        }
