from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db import transaction

from bookings.models import Faculty, Participant, Staff, Student


class RegisterForm(UserCreationForm):
    par_first = forms.CharField(max_length=255, label='First name')
    par_mi = forms.CharField(max_length=1, required=False, label='Middle initial')
    par_last = forms.CharField(max_length=255, label='Last name')
    birth_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    department = forms.CharField(max_length=255)
    participant_type = forms.ChoiceField(choices=Participant.type.choices)

    # only one of these applies, depending on participant_type
    year_level = forms.IntegerField(min_value=1, max_value=4, required=False)
    course_instructed = forms.CharField(max_length=255, required=False)
    role = forms.CharField(max_length=255, required=False)

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']

    def clean_birth_date(self):
        value = self.cleaned_data['birth_date']
        if value.year < 1900:
            raise forms.ValidationError('Year must be 1900 or later.')
        return value

    def clean(self):
        cleaned = super().clean()
        required_field = {
            'Student': 'year_level',
            'Faculty': 'course_instructed',
            'Staff': 'role',
        }.get(cleaned.get('participant_type'))
        if required_field and not cleaned.get(required_field):
            self.add_error(required_field, 'This field is required for the selected type.')
        return cleaned

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=True)  # signal creates the Profile

        common = dict(
            user=user,
            par_first=self.cleaned_data['par_first'],
            par_mi=self.cleaned_data['par_mi'],
            par_last=self.cleaned_data['par_last'],
            birth_date=self.cleaned_data['birth_date'],
            department=self.cleaned_data['department'],
        )
        ptype = self.cleaned_data['participant_type']
        if ptype == 'Student':
            Student.objects.create(**common, year_level=self.cleaned_data['year_level'])
        elif ptype == 'Faculty':
            Faculty.objects.create(**common, course_instructed=self.cleaned_data['course_instructed'])
        else:
            Staff.objects.create(**common, role=self.cleaned_data['role'])
        return user


class ParticipantUpdateForm(forms.ModelForm):
    birth_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
    )

    field_order = ['par_first', 'par_mi', 'par_last', 'birth_date', 'department']

    class Meta:
        model = Participant
        fields = ['par_first', 'par_mi', 'par_last', 'department']
        labels = {
            'par_first': 'First Name',
            'par_mi': 'Middle Initial',
            'par_last': 'Last Name',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.initial['birth_date'] = self.instance.birth_date

    def clean_birth_date(self):
        value = self.cleaned_data['birth_date']
        if value.year < 1900:
            raise forms.ValidationError('Year must be 1900 or later.')
        self.instance.birth_date = value
        return value
