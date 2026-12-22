from django import forms

from .models import Profile


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['display_name', 'bio', 'avatar']
        labels = {
            'display_name': '表示名',
            'bio': '自己紹介',
            'avatar': 'プロフィール画像',
        }
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
        }
