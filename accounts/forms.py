from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db import transaction

from bookings.models import Participant, Student, Faculty, Staff


class RegisterForm(UserCreationForm):
    name = forms.CharField(max_length=255)
    birth_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    department = forms.CharField(max_length=255)
    participant_type = forms.ChoiceField(choices=Participant.type.choices)

    # only one of these applies, depending on participant_type
    year_level = forms.IntegerField(min_value=1, max_value=4, required=False)
    course_instructed = forms.CharField(max_length=255, required=False)
    staff_role = forms.CharField(max_length=255, required=False)

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']

    def clean(self):
        cleaned = super().clean()
        required_field = {
            'Student': 'year_level',
            'Faculty': 'course_instructed',
            'Staff': 'staff_role',
        }.get(cleaned.get('participant_type'))
        if required_field and not cleaned.get(required_field):
            self.add_error(required_field, 'This field is required for the selected type.')
        return cleaned

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=True)  # signal creates the Profile

        common = dict(
            user=user,
            name=self.cleaned_data['name'],
            birth_date=self.cleaned_data['birth_date'],
            department=self.cleaned_data['department'],
        )
        ptype = self.cleaned_data['participant_type']
        if ptype == 'Student':
            Student.objects.create(**common, year_level=self.cleaned_data['year_level'])
        elif ptype == 'Faculty':
            Faculty.objects.create(**common, course_instructed=self.cleaned_data['course_instructed'])
        else:
            Staff.objects.create(**common, role=self.cleaned_data['staff_role'])
        return user


class ParticipantUpdateForm(forms.ModelForm):
    class Meta:
        model = Participant
        fields = ['name', 'birth_date', 'department']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }
