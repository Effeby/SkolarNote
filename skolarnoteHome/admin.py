from django.contrib import admin
from .models import Course, Chapter, Subtitle, Assignment
from .models import Timetable
from django import forms
from django.contrib.auth import get_user_model
from .models import Enrollment, Attendance, StudentProfile, AttendanceSession, Course

User = get_user_model()

class CourseAdminForm(forms.ModelForm):
	# restrict students queryset to users with student role when possible
	try:
		from accounts.models import CustomUser as _CustomUser
		student_qs = User.objects.filter(role=_CustomUser.ETUDIANT)
	except Exception:
		student_qs = User.objects.all()

	students = forms.ModelMultipleChoiceField(
		queryset=student_qs,
		required=False,
		widget=admin.widgets.FilteredSelectMultiple('Étudiants', is_stacked=False)
	)

	class Meta:
		model = Course
		fields = '__all__'

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		if self.instance and self.instance.pk:
			self.fields['students'].initial = [e.student_id for e in self.instance.enrollments.all()]


class SubtitleInline(admin.TabularInline):
	model = Subtitle
	extra = 1


class ChapterInline(admin.TabularInline):
	model = Chapter
	extra = 1


class EnrollmentInline(admin.TabularInline):
	model = Enrollment
	extra = 1
	autocomplete_fields = ('student',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
	form = CourseAdminForm
	list_display = ('name', 'professor', 'is_published', 'created_at')
	list_filter = ('is_published', 'created_at')
	search_fields = ('name', 'professor__email')
	inlines = [EnrollmentInline, ChapterInline]

	def save_model(self, request, obj, form, change):
		# save course first
		super().save_model(request, obj, form, change)
		# sync enrollments
		selected = form.cleaned_data.get('students')
		if selected is None:
			return
		selected_ids = set(u.id for u in selected)
		existing_ids = set(obj.enrollments.values_list('student_id', flat=True))
		# create missing enrollments
		for uid in selected_ids - existing_ids:
			Enrollment.objects.create(course=obj, student_id=uid)
		# remove unchecked enrollments
		for uid in existing_ids - selected_ids:
			Enrollment.objects.filter(course=obj, student_id=uid).delete()


@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
	list_display = ('title', 'course', 'order')
	inlines = [SubtitleInline]


@admin.register(Subtitle)
class SubtitleAdmin(admin.ModelAdmin):
	list_display = ('title', 'chapter', 'order')


from .models import Enrollment, Attendance, StudentProfile, AttendanceSession


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
	list_display = ('course', 'student', 'created_at')
	search_fields = ('student__email', 'course__name')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
	list_display = ('date', 'course', 'student', 'present')
	list_filter = ('date', 'present')


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
	list_display = ('user', 'classe', 'filiere')
	search_fields = ('user__email', 'user__first_name', 'user__last_name')


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
	list_display = ('course', 'date', 'finished', 'finished_at')
	list_filter = ('finished', 'date')


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
	list_display = ('name', 'course', 'created_by', 'assignment_type', 'due_date', 'notification_sent', 'created_at')
	list_filter = ('assignment_type', 'notification_sent', 'created_at')
	search_fields = ('name', 'course__name', 'created_by__email')
	raw_id_fields = ('course', 'created_by')

@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = ('professor', 'file', 'uploaded_at')
    list_filter = ('uploaded_at', 'professor')
    search_fields = ('professor__email', 'professor__nom', 'professor__prenom')
    raw_id_fields = ('professor',)