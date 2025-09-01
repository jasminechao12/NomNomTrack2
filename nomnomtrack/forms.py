from django import forms
from django.contrib.auth.forms import authenticate
from django.contrib.auth.models import User

from nomnomtrack.models import Profile

MAX_UPLOAD_SIZE = 2500000


class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=100, 
        widget=forms.TextInput(attrs={'style': 'font-size: 18px;', 'id': 'id_username'})
    )
    password = forms.CharField(
        max_length=100, 
        widget=forms.PasswordInput(attrs={'style': 'font-size: 18px;', 'id': 'id_password'})
    )
    def clean(self):
        # Calls our parent (forms.Form) .clean function
        # Gets a dictionary of cleaned data as a result
        cleaned_data = super().clean()

        # Confirms that the two password fields match
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')
        user = authenticate(username=username, password=password)
        if not user:
            raise forms.ValidationError("Invalid username/password")

        # We must return the cleaned data we got from our parent.
        return cleaned_data


class RegisterForm(forms.Form):
    first_name = forms.CharField(max_length=20,
                    widget=forms.TextInput(attrs={'id': 'id_first_name'}))
    last_name  = forms.CharField(max_length=20,
                    widget=forms.TextInput(attrs={'id': 'id_last_name'}))
    email      = forms.CharField(max_length=50,
                    widget = forms.EmailInput(attrs={'id': 'id_email'}))
    username   = forms.CharField(max_length=20,
                    widget=forms.TextInput(attrs={'id': 'id_username'}))
    password1  = forms.CharField(max_length=200,
                                label='Password', 
                                widget=forms.PasswordInput(attrs={'id': 'id_password'}))
    password2  = forms.CharField(max_length=200,
                                 label='Confirm password',  
                                 widget=forms.PasswordInput(attrs={'id': 'id_confirm_password'}))

    # Customizes form validation for properties that apply to more than one field.
    # Overrides the forms.Form.clean function.
    def clean(self):
        # Calls our parent (forms.Form) .clean function
        # Gets a dictionary of cleaned data as a result
        cleaned_data = super().clean()

        # Add an extra validation
        # Confirms that the two password fields match
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            # Generates a form error (non-field error)
            raise forms.ValidationError("Passwords did not match.")

        # We must return the cleaned data we got from our parent.
        return cleaned_data

    # Customizes form validation for the username field.
    def clean_username(self):
        # Confirms that the username is not already present in the User model database.
        username = self.cleaned_data.get('username')
        if User.objects.filter(username__exact=username):
            # Generates a field error specific to the field (username here)
            raise forms.ValidationError("Username is already taken.")

        # We must return the cleaned data we got from the cleaned_data dictionary
        return username
    

class ProfileForm(forms.ModelForm):
    def __init__(self, *args, require_goal=False, **kwargs):
        self.require_goal = require_goal
        super().__init__(*args, **kwargs)

    class Meta:
        model = Profile
        fields = ['calorie_goal', 'profile_pic']

    def clean_profile_pic(self):
        image = self.files.get('profile_pic')
        if image is None:
            return None
        if not hasattr(image, 'content_type') or not image.content_type.startswith('image'):
            raise forms.ValidationError('File type is not an image')
        if image.size > MAX_UPLOAD_SIZE:
            raise forms.ValidationError(f'File too big (max size is {MAX_UPLOAD_SIZE} bytes)')
        return image

    def clean_calorie_goal(self):
        calorie_goal = self.cleaned_data.get('calorie_goal')

        if self.require_goal and calorie_goal in [None, '']:
            raise forms.ValidationError('Calorie goal is required.')

        if calorie_goal in [None, '']:
            return self.instance.calorie_goal  # keep old value during profile edit

        if calorie_goal <= 800:
            raise forms.ValidationError('Calorie goal is too small')
        if calorie_goal >= 10000:
            raise forms.ValidationError('Calorie goal is too large')

        return calorie_goal