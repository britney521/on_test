from ckeditor.fields import RichTextFormField
from django import forms
from django.forms import ValidationError

from app import models
from app.models import User


class BootStrapModelForm(forms.ModelForm):
    '样式父类，继承于ModelForm'
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():  # 遍历字段元素列表
            if name == 'agree':
                field.widget.attrs['placeholder'] = field.label
            else:
                field.widget.attrs = {'class': 'form-control', 'placeholder': field.label}


class LoginForm(BootStrapModelForm):
    password = forms.CharField(
        label='密码',
        widget=forms.PasswordInput(render_value=True),
        required=True  # 不能为空
    )

    class Meta:
        model = models.User
        fields = ['username','password']

    def clean_password(self):
        pwd = self.cleaned_data.get('password')
        return pwd


class RegisterForm(BootStrapModelForm):

    password = forms.CharField(
        label='密码',
        widget=forms.PasswordInput(render_value=True),
        required=True  # 不能为空
    )
    comfirmpassword = forms.CharField(
        label='确认密码',
        widget=forms.PasswordInput(render_value=True),
        required=True#
    )


    class Meta:
        model = models.User
        exclude = ('role','score')


    def clean_password(self):
        pwd = self.cleaned_data.get('password')
        return pwd
    def clean_comfirmpassword(self):
        '''钩子函数进行比较两次的输入'''
        pwd = self.cleaned_data.get('password')
        confirm = self.cleaned_data.get('comfirmpassword')
        if confirm != pwd:
            raise ValidationError('密码不一致') #产生一个错误信息
        return confirm



    def clean_username(self):
        username = self.cleaned_data.get('username')
        if models.User.objects.filter(username=username).exists():
            raise forms.ValidationError('User name already exists.')

        return username

class ResetForm(BootStrapModelForm):

    oldpassword = forms.CharField(
        label='旧密码',
        widget=forms.PasswordInput(render_value=True),
        required=True  # 不能为空
    )
    newpassword = forms.CharField(
        label='新密码',
        widget=forms.PasswordInput(render_value=True),
        required=True  # 不能为空
    )
    comfirmpassword = forms.CharField(
        label='确认密码',
        widget=forms.PasswordInput(render_value=True),
        required=True#
    )

    class Meta:
        model = models.User
        fields = []


    def clean_comfirmpassword(self):
        '''钩子函数进行比较两次的输入'''
        pwd = self.cleaned_data.get('newpassword')
        confirm = self.cleaned_data.get('comfirmpassword')
        if confirm != pwd:
            raise ValidationError('密码不一致') #产生一个错误信息
        return confirm


class UserForm(BootStrapModelForm):

    class Meta:
        model = User
        fields = ['username', 'avatar', 'password']

