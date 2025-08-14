from django import forms
from .models import *
from django.forms import BaseFormSet,DateInput, DateTimeInput, TimeInput, CheckboxInput, Textarea, TextInput


class TeamLiveForm(forms.Form):
	team_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	member = forms.MultipleChoiceField( choices=[], required=True, widget=forms.SelectMultiple(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		member_list = kwargs.pop('member_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_member = initial_data.get('member', '')
		super().__init__(*args, **kwargs)
		self.fields['member'].choices = [('', '---select---')] + [(item.get('id', ''), item.get('first_name', '')) for item in member_list ]
		if selected_member:
			self.fields['member'].initial = selected_member

class TeamLiveUpdateForm(forms.Form):
	team_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	member = forms.MultipleChoiceField( choices=[], required=True, widget=forms.SelectMultiple(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		member_list = kwargs.pop('member_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_member = initial_data.get('member', '')
		super().__init__(*args, **kwargs)
		self.fields['member'].choices = [('', '---select---')] + [(item.get('id', ''), item.get('first_name', '')) for item in member_list ]
		if selected_member:
			self.fields['member'].initial = selected_member


class DepartmentLiveForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
class DepartmentLiveUpdateForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))

class LeaveTypeLiveForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))
class LeaveTypeLiveUpdateForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))

class SchemeNameLiveForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
class SchemeNameLiveUpdateForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))

class DesignationLiveForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))
class DesignationLiveUpdateForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))

class ShiftMasterLiveForm(forms.Form):
	shift_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	from_time =  forms.TimeField(required=True, widget=forms.TimeInput(attrs={"type": "time","class": "form-control"}))
	to_time =  forms.TimeField(required=True, widget=forms.TimeInput(attrs={"type": "time","class": "form-control"}))
	late_hours = forms.FloatField(required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
class ShiftMasterLiveUpdateForm(forms.Form):
	shift_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	from_time =  forms.TimeField(required=True, widget=forms.TimeInput(attrs={"type": "time","class": "form-control"}))
	to_time =  forms.TimeField(required=True, widget=forms.TimeInput(attrs={"type": "time","class": "form-control"}))
	late_hours = forms.FloatField(required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))

class TrainingTypeLiveForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
class TrainingTypeLiveUpdateForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))

class GoalLiveForm(forms.Form):
	title = forms.CharField(max_length=200, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	deadline = forms.DateTimeField(required=True, widget=forms.DateTimeInput(attrs={"type": "datetime-local","class": "form-control"}))
	status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	priority = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	progress = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	team = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		team_list = kwargs.pop('team_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_team = initial_data.get('team', '')
		super().__init__(*args, **kwargs)
		self.fields['team'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('team_name', '')) for record in team_list for item in record.get('obj', [])]
		if selected_team:
			self.fields['team'].initial = selected_team

class GoalLiveUpdateForm(forms.Form):
	title = forms.CharField(max_length=200, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	deadline = forms.DateTimeField(required=True, widget=forms.DateTimeInput(attrs={"type": "datetime-local","class": "form-control"}))
	status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	priority = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	progress = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	team = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		team_list = kwargs.pop('team_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_team = initial_data.get('team', '')
		super().__init__(*args, **kwargs)
		self.fields['team'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('team_name', '')) for record in team_list for item in record.get('obj', [])]
		if selected_team:
			self.fields['team'].initial = selected_team


class JobPositionLiveForm(forms.Form):
	title = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	department = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	requirements = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	responsibilities = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	salary_range_from = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	salary_range_to = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	employment_type = forms.CharField(max_length=50, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	status_level = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		department_list = kwargs.pop('department_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_department = initial_data.get('department', '')
		super().__init__(*args, **kwargs)
		self.fields['department'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in department_list for item in record.get('obj', [])]
		if selected_department:
			self.fields['department'].initial = selected_department

class JobPositionLiveUpdateForm(forms.Form):
	title = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	department = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	requirements = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	responsibilities = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	salary_range_from = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	salary_range_to = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	employment_type = forms.CharField(max_length=50, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	status_level = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		department_list = kwargs.pop('department_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_department = initial_data.get('department', '')
		super().__init__(*args, **kwargs)
		self.fields['department'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in department_list for item in record.get('obj', [])]
		if selected_department:
			self.fields['department'].initial = selected_department


class StaffLiveForm(forms.Form):
	
	staff_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	last_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	phone_number = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	email = forms.EmailField(
        required=True, 
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )
	designation = forms.ChoiceField(required=False, widget=forms.Select(attrs={"class": "form-control"}))
	department = forms.ChoiceField(required=False, widget=forms.Select(attrs={"class": "form-control"}))
	user = forms.ChoiceField(required=False, widget=forms.Select(attrs={"class": "form-control"}))
	base_salary = forms.FloatField(required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	father_name = forms.CharField(max_length=100, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	mother_name = forms.CharField(max_length=100, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	date_of_birth = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	date_of_joining = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	marital_status = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	current_address = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	permanent_address = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	qualification = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	work_experience = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	note = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	staff_status = forms.BooleanField(required=False,widget=forms.CheckboxInput())
	disable_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	employment_type = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	tax_id = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	bank_account_number = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	bank_name = forms.CharField(max_length=50, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	bank_branch = forms.CharField(max_length=50, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	emergency_contact_name = forms.CharField(max_length=100, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	emergency_contact_phone = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	emergency_contact_relationship = forms.CharField(max_length=50, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		user_list = kwargs.pop('user_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_user = initial_data.get('user', '')
		designation_list = kwargs.pop('designation_choice', [])
		selected_designation = initial_data.get('designation', '')
		department_list = kwargs.pop('department_choice', [])
		selected_department = initial_data.get('department', '')
		super().__init__(*args, **kwargs)
		self.fields['user'].choices = [('', '---select---')] + [(item.get('id', ''), item.get('name', '')) for item in user_list ]
		self.fields['designation'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in designation_list for item in record.get('obj', [])]
		self.fields['department'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in department_list for item in record.get('obj', [])]
		if selected_user:
			self.fields['user'].initial = selected_user
		if selected_designation:
			self.fields['designation'].initial = selected_designation
		if selected_department:
			self.fields['department'].initial = selected_department

class StaffLiveUpdateForm(forms.Form):
	
	staff_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	last_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	email = forms.EmailField(
        required=True, 
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )
	phone_number = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	designation = forms.ChoiceField(required=False, widget=forms.Select(attrs={"class": "form-control"}))
	department = forms.ChoiceField(required=False, widget=forms.Select(attrs={"class": "form-control"}))
	user = forms.ChoiceField(required=False, widget=forms.Select(attrs={"class": "form-control"}))
	base_salary = forms.DecimalField(max_digits=10, decimal_places=2, required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	father_name = forms.CharField(max_length=100, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	mother_name = forms.CharField(max_length=100, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	date_of_birth = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	date_of_joining = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	marital_status = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	current_address = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	permanent_address = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	qualification = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	work_experience = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	note = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	staff_status = forms.BooleanField(required=False,widget=forms.CheckboxInput())
	disable_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	employment_type = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	tax_id = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	bank_account_number = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	bank_name = forms.CharField(max_length=50, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	bank_branch = forms.CharField(max_length=50, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	emergency_contact_name = forms.CharField(max_length=100, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	emergency_contact_phone = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	emergency_contact_relationship = forms.CharField(max_length=50, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		user_list = kwargs.pop('user_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_user = initial_data.get('user', '')
		designation_list = kwargs.pop('designation_choice', [])
		selected_designation = initial_data.get('designation', '')
		department_list = kwargs.pop('department_choice', [])
		selected_department = initial_data.get('department', '')
		super().__init__(*args, **kwargs)
		self.fields['user'].choices = [('', '---select---')] + [(item.get('id', ''), item.get('name', '')) for item in user_list ]
		self.fields['designation'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in designation_list for item in record.get('obj', [])]
		self.fields['department'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in department_list for item in record.get('obj', [])]
		if selected_user:
			self.fields['user'].initial = selected_user
		if selected_designation:
			self.fields['designation'].initial = selected_designation
		if selected_department:
			self.fields['department'].initial = selected_department


class TrainingProgramLiveForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	training_type = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	duration = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		training_type_list = kwargs.pop('training_type_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_training_type = initial_data.get('training_type', '')
		super().__init__(*args, **kwargs)
		self.fields['training_type'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in training_type_list for item in record.get('obj', [])]
		if selected_training_type:
			self.fields['training_type'].initial = selected_training_type

class TrainingProgramLiveUpdateForm(forms.Form):
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	training_type = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	duration = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		training_type_list = kwargs.pop('training_type_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_training_type = initial_data.get('training_type', '')
		super().__init__(*args, **kwargs)
		self.fields['training_type'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in training_type_list for item in record.get('obj', [])]
		if selected_training_type:
			self.fields['training_type'].initial = selected_training_type


class GoalProgressLiveForm(forms.Form):
	goal = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	progress_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	progress_description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	progress_percentage = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		goal_list = kwargs.pop('goal_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_goal = initial_data.get('goal', '')
		super().__init__(*args, **kwargs)
		self.fields['goal'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('title', '')) for record in goal_list for item in record.get('obj', [])]
		if selected_goal:
			self.fields['goal'].initial = selected_goal

class GoalProgressLiveUpdateForm(forms.Form):
	goal = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	progress_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	progress_description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	progress_percentage = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		goal_list = kwargs.pop('goal_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_goal = initial_data.get('goal', '')
		super().__init__(*args, **kwargs)
		self.fields['goal'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('title', '')) for record in goal_list for item in record.get('obj', [])]
		if selected_goal:
			self.fields['goal'].initial = selected_goal


class TaskLiveForm(forms.Form):
	title = forms.CharField(max_length=200, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	deadline = forms.DateTimeField(required=True, widget=forms.DateTimeInput(attrs={"type": "datetime-local","class": "form-control"}))
	assigned_to = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	goal = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	priority = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	progress = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		assigned_to_list = kwargs.pop('assigned_to_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_assigned_to = initial_data.get('assigned_to', '')
		goal_list = kwargs.pop('goal_choice', [])
		selected_goal = initial_data.get('goal', '')
		super().__init__(*args, **kwargs)
		self.fields['assigned_to'].choices = [('', '---select---')] + [(item.get('id', ''), item.get('first_name', '')) for item in assigned_to_list ]
		self.fields['goal'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('title', '')) for record in goal_list for item in record.get('obj', [])]
		if selected_assigned_to:
			self.fields['assigned_to'].initial = selected_assigned_to
		if selected_goal:
			self.fields['goal'].initial = selected_goal

class TaskLiveUpdateForm(forms.Form):
	title = forms.CharField(max_length=200, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	deadline = forms.DateTimeField(required=True, widget=forms.DateTimeInput(attrs={"type": "datetime-local","class": "form-control"}))
	assigned_to = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	goal = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	priority = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	progress = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		assigned_to_list = kwargs.pop('assigned_to_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_assigned_to = initial_data.get('assigned_to', '')
		goal_list = kwargs.pop('goal_choice', [])
		selected_goal = initial_data.get('goal', '')
		super().__init__(*args, **kwargs)
		self.fields['assigned_to'].choices = [('', '---select---')] + [(item.get('id', ''), item.get('first_name', '')) for item in assigned_to_list ]
		self.fields['goal'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('title', '')) for record in goal_list for item in record.get('obj', [])]
		if selected_assigned_to:
			self.fields['assigned_to'].initial = selected_assigned_to
		if selected_goal:
			self.fields['goal'].initial = selected_goal


class CandidateLiveForm(forms.Form):
	first_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	last_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	email = forms.EmailField(required=True, widget=forms.TextInput(attrs={"type": "email","class": "form-control"}))
	phone_number = forms.CharField(max_length=15, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	resume = forms.FileField(required=True,widget=forms.ClearableFileInput(attrs={"class": "form-control-file"}))
	cover_letter = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	applied_position = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	applied_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	
	def __init__(self, *args, **kwargs):
		applied_position_list = kwargs.pop('applied_position_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_applied_position = initial_data.get('applied_position', '')
		super().__init__(*args, **kwargs)
		self.fields['applied_position'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('title', '')) for record in applied_position_list for item in record.get('obj', [])]
		if selected_applied_position:
			self.fields['applied_position'].initial = selected_applied_position

class CandidateLiveUpdateForm(forms.Form):
	first_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	last_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	email = forms.EmailField(required=True, widget=forms.TextInput(attrs={"type": "email","class": "form-control"}))
	phone_number = forms.CharField(max_length=15, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	resume = forms.FileField(required=True,widget=forms.ClearableFileInput(attrs={"class": "form-control-file"}))
	cover_letter = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	applied_position = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	applied_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	
	def __init__(self, *args, **kwargs):
		applied_position_list = kwargs.pop('applied_position_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_applied_position = initial_data.get('applied_position', '')
		super().__init__(*args, **kwargs)
		self.fields['applied_position'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('title', '')) for record in applied_position_list for item in record.get('obj', [])]
		if selected_applied_position:
			self.fields['applied_position'].initial = selected_applied_position


class AttendanceRecordLiveForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	check_in_time =  forms.TimeField(required=False, widget=forms.TimeInput(attrs={"type": "time","class": "form-control"}))
	check_out_time =  forms.TimeField(required=False, widget=forms.TimeInput(attrs={"type": "time","class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff

class AttendanceRecordLiveUpdateForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	check_in_time =  forms.TimeField(required=False, widget=forms.TimeInput(attrs={"type": "time","class": "form-control"}))
	check_out_time =  forms.TimeField(required=False, widget=forms.TimeInput(attrs={"type": "time","class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff


class AttendanceSummaryLiveForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	month = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	year = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	total_days = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	present_days = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	absent_days = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	late_days = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	leave_days = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff

class AttendanceSummaryLiveUpdateForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	month = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	year = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	total_days = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	present_days = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	absent_days = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	late_days = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	leave_days = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff


class BenefitLiveForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	amount = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff

class BenefitLiveUpdateForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	amount = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff


class CompensationLiveForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	yearly_salary = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	pay_frequency = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff

class CompensationLiveUpdateForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	yearly_salary = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	pay_frequency = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff


class DeductionLiveForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	amount = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff

class DeductionLiveUpdateForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	amount = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff


class LeaveBalanceLiveForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	leave_type = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	total_balance = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	available_balance = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		leave_type_list = kwargs.pop('leave_type_choice', [])
		selected_leave_type = initial_data.get('leave_type', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		self.fields['leave_type'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in leave_type_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff
		if selected_leave_type:
			self.fields['leave_type'].initial = selected_leave_type

class LeaveBalanceLiveUpdateForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	leave_type = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	total_balance = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	available_balance = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		leave_type_list = kwargs.pop('leave_type_choice', [])
		selected_leave_type = initial_data.get('leave_type', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		self.fields['leave_type'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in leave_type_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff
		if selected_leave_type:
			self.fields['leave_type'].initial = selected_leave_type


class LeaveRequestLiveForm(forms.Form):
    # staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
    leave_type = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
    
    # Update leave_date field to use TextInput instead of Textarea
    leave_date = forms.CharField(required=False, widget=forms.TextInput(attrs={"class": "form-control", "id": "leaveDateField", "placeholder": "Select Leave Dates"}))
    
    lop = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={"class": "form-control"}))
    # n_of_days = forms.IntegerField(required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
    reason = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
    # status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))

    def __init__(self, *args, **kwargs):
        # staff_list = kwargs.pop('staff_choice', [])
        initial_data = kwargs.get("initial", {})
        # selected_staff = initial_data.get('staff', '')
        leave_type_list = kwargs.pop('leave_type_choice', [])
        selected_leave_type = initial_data.get('leave_type', '')
        super().__init__(*args, **kwargs)
        # self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
        self.fields['leave_type'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in leave_type_list for item in record.get('obj', [])]
        # if selected_staff:
        #     self.fields['staff'].initial = selected_staff
        if selected_leave_type:
            self.fields['leave_type'].initial = selected_leave_type


# class LeaveRequestLiveForm(forms.Form):
#     leave_type = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
#     leave_date = forms.CharField(required=False, widget=forms.TextInput(attrs={"class": "form-control", "id": "leaveDateField", "placeholder": "Select Leave Dates"}))
#     lop = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={"class": "form-control"}))
#     reason = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))

#     def __init__(self, *args, **kwargs):
#         # Extract custom arguments (staff_choice, leave_type_choice)
#         staff_choice = kwargs.pop('staff_choice', [])
#         leave_type_choice = kwargs.pop('leave_type_choice', [])
        
#         # Extract initial data
#         initial_data = kwargs.get("initial", {})
#         selected_leave_type = initial_data.get('leave_type', '')

#         super().__init__(*args, **kwargs)

#         # Set choices for leave_type field
#         self.fields['leave_type'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in leave_type_choice for item in record.get('obj', [])]

#         # Set initial value for leave_type if available
#         if selected_leave_type:
#             self.fields['leave_type'].initial = selected_leave_type

class LeaveRequestLiveUpdateForm(forms.Form):
    # staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
    leave_type = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
    
    # Update leave_date field to use TextInput instead of Textarea
    leave_date = forms.CharField(required=False, widget=forms.TextInput(attrs={"class": "form-control", "id": "leaveDateField", "placeholder": "Select Leave Dates"}))
    
    lop = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={"class": "form-control"}))
    # n_of_days = forms.IntegerField(required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
    reason = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
    # status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))

    def __init__(self, *args, **kwargs):
        # staff_list = kwargs.pop('staff_choice', [])
        initial_data = kwargs.get("initial", {})
        # selected_staff = initial_data.get('staff', '')
        leave_type_list = kwargs.pop('leave_type_choice', [])
        selected_leave_type = initial_data.get('leave_type', '')
        super().__init__(*args, **kwargs)
        # self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
        self.fields['leave_type'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in leave_type_list for item in record.get('obj', [])]
        # if selected_staff:
        #     self.fields['staff'].initial = selected_staff
        if selected_leave_type:
            self.fields['leave_type'].initial = selected_leave_type


# class LeaveRequestLiveUpdateForm(forms.Form):
# 	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
# 	leave_type = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
# 	leave_date = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
# 	lop = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
# 	no_of_days = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
# 	reason = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
# 	# status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
# 	def __init__(self, *args, **kwargs):
# 		staff_list = kwargs.pop('staff_choice', [])
# 		initial_data = kwargs.get("initial", {})
# 		selected_staff = initial_data.get('staff', '')
# 		leave_type_list = kwargs.pop('leave_type_choice', [])
# 		selected_leave_type = initial_data.get('leave_type', '')
# 		super().__init__(*args, **kwargs)
# 		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
# 		self.fields['leave_type'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in leave_type_list for item in record.get('obj', [])]
# 		if selected_staff:
# 			self.fields['staff'].initial = selected_staff
# 		if selected_leave_type:
# 			self.fields['leave_type'].initial = selected_leave_type


class PayrollLiveForm(forms.Form):
	staff_id = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	period_start = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	period_end = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	base_salary = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	total_security_rates = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	total_benefits = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	total_deductions = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	net_pay = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	date_processed = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_id_list = kwargs.pop('staff_id_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff_id = initial_data.get('staff_id', '')
		super().__init__(*args, **kwargs)
		self.fields['staff_id'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_id_list for item in record.get('obj', [])]
		if selected_staff_id:
			self.fields['staff_id'].initial = selected_staff_id

class PayrollLiveUpdateForm(forms.Form):
	staff_id = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	period_start = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	period_end = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	base_salary = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	total_security_rates = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	total_benefits = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	total_deductions = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	net_pay = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	date_processed = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_id_list = kwargs.pop('staff_id_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff_id = initial_data.get('staff_id', '')
		super().__init__(*args, **kwargs)
		self.fields['staff_id'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_id_list for item in record.get('obj', [])]
		if selected_staff_id:
			self.fields['staff_id'].initial = selected_staff_id


class SocialSecuritySchemeLiveForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	scheme_name = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	contribution_rate = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		scheme_name_list = kwargs.pop('scheme_name_choice', [])
		selected_scheme_name = initial_data.get('scheme_name', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		self.fields['scheme_name'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in scheme_name_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff
		if selected_scheme_name:
			self.fields['scheme_name'].initial = selected_scheme_name

class SocialSecuritySchemeLiveUpdateForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	scheme_name = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	contribution_rate = forms.FloatField( required=True, widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		scheme_name_list = kwargs.pop('scheme_name_choice', [])
		selected_scheme_name = initial_data.get('scheme_name', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		self.fields['scheme_name'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in scheme_name_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff
		if selected_scheme_name:
			self.fields['scheme_name'].initial = selected_scheme_name


class StaffShiftHistoryLiveForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	shift = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		shift_list = kwargs.pop('shift_choice', [])
		selected_shift = initial_data.get('shift', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		self.fields['shift'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('shift_name', '')) for record in shift_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff
		if selected_shift:
			self.fields['shift'].initial = selected_shift

class StaffShiftHistoryLiveUpdateForm(forms.Form):
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	shift = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		shift_list = kwargs.pop('shift_choice', [])
		selected_shift = initial_data.get('shift', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		self.fields['shift'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('shift_name', '')) for record in shift_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff
		if selected_shift:
			self.fields['shift'].initial = selected_shift


class StaffShiftMappingLiveForm(forms.Form):
	staff = forms.ChoiceField(choices=[],required=True, widget=forms.Select(attrs={"class": "form-control"}))
	shift = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		shift_list = kwargs.pop('shift_choice', [])
		selected_shift = initial_data.get('shift', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		self.fields['shift'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('shift_name', '')) for record in shift_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff
		if selected_shift:
			self.fields['shift'].initial = selected_shift

class StaffShiftMappingLiveUpdateForm(forms.Form):
	staff = forms.ChoiceField(choices=[],required=True, widget=forms.Select(attrs={"class": "form-control"}))
	shift = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		staff_list = kwargs.pop('staff_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_staff = initial_data.get('staff', '')
		shift_list = kwargs.pop('shift_choice', [])
		selected_shift = initial_data.get('shift', '')
		super().__init__(*args, **kwargs)
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		self.fields['shift'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('shift_name', '')) for record in shift_list for item in record.get('obj', [])]
		if selected_staff:
			self.fields['staff'].initial = selected_staff
		if selected_shift:
			self.fields['shift'].initial = selected_shift


class TrainingScheduleLiveForm(forms.Form):
	training_program = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	staff = forms.MultipleChoiceField( choices=[], required=True, widget=forms.SelectMultiple(attrs={"class": "form-control"}))
	start_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	end_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	def __init__(self, *args, **kwargs):
		training_program_list = kwargs.pop('training_program_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_training_program = initial_data.get('training_program', '')
		staff_list = kwargs.pop('staff_choice', [])
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['training_program'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in training_program_list for item in record.get('obj', [])]
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_training_program:
			self.fields['training_program'].initial = selected_training_program
		if selected_staff:
			self.fields['staff'].initial = selected_staff

class TrainingScheduleLiveUpdateForm(forms.Form):
	training_program = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	staff = forms.MultipleChoiceField( choices=[], required=True, widget=forms.SelectMultiple(attrs={"class": "form-control"}))
	start_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	end_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	def __init__(self, *args, **kwargs):
		training_program_list = kwargs.pop('training_program_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_training_program = initial_data.get('training_program', '')
		staff_list = kwargs.pop('staff_choice', [])
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['training_program'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('name', '')) for record in training_program_list for item in record.get('obj', [])]
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_training_program:
			self.fields['training_program'].initial = selected_training_program
		if selected_staff:
			self.fields['staff'].initial = selected_staff

class TaskProgressLiveForm(forms.Form):
	task = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	progress_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	progress_description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	progress_percentage = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		task_list = kwargs.pop('task_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_task = initial_data.get('task', '')
		super().__init__(*args, **kwargs)
		self.fields['task'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('title', '')) for record in task_list for item in record.get('obj', [])]
		if selected_task:
			self.fields['task'].initial = selected_task

class TaskProgressLiveUpdateForm(forms.Form):
	task = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	progress_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	progress_description = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	progress_percentage = forms.IntegerField(required=True,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		task_list = kwargs.pop('task_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_task = initial_data.get('task', '')
		super().__init__(*args, **kwargs)
		self.fields['task'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('title', '')) for record in task_list for item in record.get('obj', [])]
		if selected_task:
			self.fields['task'].initial = selected_task


class HiringDecisionLiveForm(forms.Form):
	candidate = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	decision_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	decision = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	comments = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		candidate_list = kwargs.pop('candidate_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_candidate = initial_data.get('candidate', '')
		super().__init__(*args, **kwargs)
		self.fields['candidate'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('first_name', '')) for record in candidate_list for item in record.get('obj', [])]
		if selected_candidate:
			self.fields['candidate'].initial = selected_candidate

class HiringDecisionLiveUpdateForm(forms.Form):
	candidate = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	decision_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	decision = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	comments = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		candidate_list = kwargs.pop('candidate_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_candidate = initial_data.get('candidate', '')
		super().__init__(*args, **kwargs)
		self.fields['candidate'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('first_name', '')) for record in candidate_list for item in record.get('obj', [])]
		if selected_candidate:
			self.fields['candidate'].initial = selected_candidate


class InterviewLiveForm(forms.Form):
	# candidate = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	interview_date = forms.DateField(
    required=True,
    widget=forms.DateInput(attrs={"type": "date", "class": "form-control"})
)
	interview_type = forms.ChoiceField(
        choices=[
            ('phone', 'Phone'),
            ('onsite', 'Onsite'),
            ('video', 'Video')
        ],
        required=True,
        widget=forms.Select(attrs={"class": "form-control"})
    )
	interviewer_name = forms.ChoiceField(required=False, widget=forms.Select(attrs={"class": "form-control"}))
	notes = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))
	# status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	# interview_feedback = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	# rating = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		# candidate_list = kwargs.pop('candidate_choice', [])
		initial_data = kwargs.get("initial", {})
		# selected_candidate = initial_data.get('candidate', '')
		interviewer_name_list = kwargs.pop('interviewer_name_choice', [])
		selected_interviewer_name = initial_data.get('interviewer_name', '')
		super().__init__(*args, **kwargs)
		# self.fields['candidate'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('first_name', '')) for record in candidate_list for item in record.get('obj', [])]
		self.fields['interviewer_name'].choices = [('', '---select---')] + [(item.get('id', ''), item.get('first_name', '')) for item in interviewer_name_list ]
		# if selected_candidate:
		# 	self.fields['candidate'].initial = selected_candidate
		if selected_interviewer_name:
			self.fields['interviewer_name'].initial = selected_interviewer_name

class InterviewLiveUpdateForm(forms.Form):
	# candidate = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	interview_date = forms.DateField(
    required=True,
    widget=forms.DateInput(attrs={"type": "date", "class": "form-control"})
)
	interview_type = forms.ChoiceField(
        choices=[
            ('phone', 'Phone'),
            ('onsite', 'Onsite'),
            ('video', 'Video')
        ],
        required=True,
        widget=forms.Select(attrs={"class": "form-control"})
    )
	interviewer_name = forms.ChoiceField(required=False, widget=forms.Select(attrs={"class": "form-control"}))
	notes = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))
	# status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	# interview_feedback = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	# rating = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		# candidate_list = kwargs.pop('candidate_choice', [])
		initial_data = kwargs.get("initial", {})
		# selected_candidate = initial_data.get('candidate', '')
		interviewer_name_list = kwargs.pop('interviewer_name_choice', [])
		selected_interviewer_name = initial_data.get('interviewer_name', '')
		super().__init__(*args, **kwargs)
		# self.fields['candidate'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('first_name', '')) for record in candidate_list for item in record.get('obj', [])]
		self.fields['interviewer_name'].choices = [('', '---select---')] + [(item.get('id', ''), item.get('first_name', '')) for item in interviewer_name_list ]
		# if selected_candidate:
		# 	self.fields['candidate'].initial = selected_candidate
		if selected_interviewer_name:
			self.fields['interviewer_name'].initial = selected_interviewer_name


class InterviewdesisionLiveForm(forms.Form):
	# candidate = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	# interview_date = forms.DateTimeField(required=True, widget=forms.DateTimeInput(attrs={"type": "datetime-local","class": "form-control"}))
	# interview_type = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	# interviewer_name = forms.ChoiceField(required=False, widget=forms.Select(attrs={"class": "form-control"}))
	# notes = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))
	status_level = forms.ChoiceField(
        choices=[
            ('hired', 'Hired'),
            ('rejected', 'Rejected')
        ],
        required=True,
        widget=forms.Select(attrs={"class": "form-control"})
    )
	interview_feedback = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	rating = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		# candidate_list = kwargs.pop('candidate_choice', [])
		# initial_data = kwargs.get("initial", {})
		# selected_candidate = initial_data.get('candidate', '')
		# interviewer_name_list = kwargs.pop('interviewer_name_choice', [])
		# selected_interviewer_name = initial_data.get('interviewer_name', '')
		super().__init__(*args, **kwargs)
		# self.fields['candidate'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('first_name', '')) for record in candidate_list for item in record.get('obj', [])]
		# self.fields['interviewer_name'].choices = [('', '---select---')] + [(item.get('id', ''), item.get('first_name', '')) for item in interviewer_name_list ]
		# if selected_candidate:
		# 	self.fields['candidate'].initial = selected_candidate
		# if selected_interviewer_name:
		# 	self.fields['interviewer_name'].initial = selected_interviewer_name

class LeaveApprovalLiveForm(forms.Form):
	leave_request = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	approved_by = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	comments = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		leave_request_list = kwargs.pop('leave_request_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_leave_request = initial_data.get('leave_request', '')
		approved_by_list = kwargs.pop('approved_by_choice', [])
		selected_approved_by = initial_data.get('approved_by', '')
		super().__init__(*args, **kwargs)
		self.fields['leave_request'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('leave_date', '')) for record in leave_request_list for item in record.get('obj', [])]
		self.fields['approved_by'].choices = [('', '---select---')] + [(item.get('id', ''), item.get('first_name', '')) for item in approved_by_list ]
		if selected_leave_request:
			self.fields['leave_request'].initial = selected_leave_request
		if selected_approved_by:
			self.fields['approved_by'].initial = selected_approved_by

class LeaveApprovalLiveUpdateForm(forms.Form):
	leave_request = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	approved_by = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	status_level = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={"class": "form-control"}))
	comments = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		leave_request_list = kwargs.pop('leave_request_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_leave_request = initial_data.get('leave_request', '')
		approved_by_list = kwargs.pop('approved_by_choice', [])
		selected_approved_by = initial_data.get('approved_by', '')
		super().__init__(*args, **kwargs)
		self.fields['leave_request'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('leave_date', '')) for record in leave_request_list for item in record.get('obj', [])]
		self.fields['approved_by'].choices = [('', '---select---')] + [(item.get('id', ''), item.get('first_name', '')) for item in approved_by_list ]
		if selected_leave_request:
			self.fields['leave_request'].initial = selected_leave_request
		if selected_approved_by:
			self.fields['approved_by'].initial = selected_approved_by


class TrainingEnrollmentLiveForm(forms.Form):
	training_schedule = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		training_schedule_list = kwargs.pop('training_schedule_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_training_schedule = initial_data.get('training_schedule', '')
		staff_list = kwargs.pop('staff_choice', [])
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['training_schedule'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('start_date', '')) for record in training_schedule_list for item in record.get('obj', [])]
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_training_schedule:
			self.fields['training_schedule'].initial = selected_training_schedule
		if selected_staff:
			self.fields['staff'].initial = selected_staff

class TrainingEnrollmentLiveUpdateForm(forms.Form):
	training_schedule = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	staff = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		training_schedule_list = kwargs.pop('training_schedule_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_training_schedule = initial_data.get('training_schedule', '')
		staff_list = kwargs.pop('staff_choice', [])
		selected_staff = initial_data.get('staff', '')
		super().__init__(*args, **kwargs)
		self.fields['training_schedule'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('start_date', '')) for record in training_schedule_list for item in record.get('obj', [])]
		self.fields['staff'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff_name', '')) for record in staff_list for item in record.get('obj', [])]
		if selected_training_schedule:
			self.fields['training_schedule'].initial = selected_training_schedule
		if selected_staff:
			self.fields['staff'].initial = selected_staff


class TrainingEvaluationLiveForm(forms.Form):
	training_enrollment = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	evaluation_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	feedback = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))
	rating = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		training_enrollment_list = kwargs.pop('training_enrollment_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_training_enrollment = initial_data.get('training_enrollment', '')
		super().__init__(*args, **kwargs)
		self.fields['training_enrollment'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff','')) for record in training_enrollment_list for item in record.get('obj', [])]
		if selected_training_enrollment:
			self.fields['training_enrollment'].initial = selected_training_enrollment

class TrainingEvaluationPALiveForm(forms.Form):
	#training_enrollment = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	evaluation_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	feedback = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))
	rating = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		#training_enrollment_list = kwargs.pop('training_enrollment_choice', [])
		initial_data = kwargs.get("initial", {})
		#selected_training_enrollment = initial_data.get('training_enrollment', '')
		super().__init__(*args, **kwargs)
		# self.fields['training_enrollment'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('staff','')) for record in training_enrollment_list for item in record.get('obj', [])]
		# if selected_training_enrollment:
		# 	self.fields['training_enrollment'].initial = selected_training_enrollment

class TrainingEvaluationLiveUpdateForm(forms.Form):
	training_enrollment = forms.ChoiceField(choices=[], required=True, widget=forms.Select(attrs={"class": "form-control"}))
	evaluation_date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date","class": "form-control"}))
	feedback = forms.CharField( required=True, widget=forms.Textarea(attrs={"class": "form-control"}))
	rating = forms.IntegerField(required=False,widget=forms.NumberInput(attrs={"class": "form-control"}))
	def __init__(self, *args, **kwargs):
		training_enrollment_list = kwargs.pop('training_enrollment_choice', [])
		initial_data = kwargs.get("initial", {})
		selected_training_enrollment = initial_data.get('training_enrollment', '')
		super().__init__(*args, **kwargs)
		self.fields['training_enrollment'].choices = [('', '---select---')] + [(item.get('code', ''), item.get('pk', '')) for record in training_enrollment_list for item in record.get('obj', [])]
		if selected_training_enrollment:
			self.fields['training_enrollment'].initial = selected_training_enrollment



class TrainingEvaluationForm(forms.Form):
    training_enrollment_id = forms.CharField(max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"}),
        required=True
    )
    evaluation_date = forms.DateField(required=True,widget=forms.DateInput(attrs={"class": "form-control","type": "date"}))
    feedback = forms.CharField(max_length=100,required=True,widget=forms.TextInput(attrs={"class": "form-control"}))
    rating = forms.IntegerField(widget=forms.NumberInput(attrs={"class": "form-control"}))