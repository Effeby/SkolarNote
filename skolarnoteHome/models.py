from django.conf import settings
from django.db import models

class Assignment(models.Model):
	"""Un devoir/programation d'évaluation créé par un professeur.

	- `assignment_type`: 'aRendre' ou 'enClasse'
	- `due_date` pour les devoirs à rendre, `compo_date` pour les compositions
	- envoie d'une notification optionnelle aux étudiants inscrits
	"""
	TYPE_CHOICES = [
		('devoirMaison', 'Devoir de maison'),
		('enClasse', 'Composition en classe'),
	]

	name = models.CharField('nom', max_length=255)
	course = models.ForeignKey('Course', on_delete=models.CASCADE, related_name='assignments')
	created_by = models.ForeignKey(
		settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_assignments'
	)
	assignment_type = models.CharField('type', max_length=20, choices=TYPE_CHOICES, default='devoirMaison')
	due_date = models.DateTimeField('date d\'échéance', null=True, blank=True)
	compo_date = models.DateTimeField('date de composition', null=True, blank=True)
	details = models.TextField('détails', blank=True)

	notification_sent = models.BooleanField('notification envoyée', default=False)
	sent_at = models.DateTimeField('date envoi', null=True, blank=True)

	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		verbose_name = 'devoir'
		verbose_name_plural = 'devoirs'
		ordering = ['-created_at']

	def __str__(self):
		return f"{self.name} ({self.course.name})"


class Timetable(models.Model):
	"""Modèle minimal pour stocker l'emploi du temps d'un professeur.

	Champs : `email` pour lier au professeur et `file` pour le PDF.
	"""
	professor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='timetables')
	file = models.FileField('fichier', upload_to='timetables/%Y/%m', help_text="PDF de l'emploi du temps")
	uploaded_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		verbose_name = 'emploi du temps'
		verbose_name_plural = 'emplois du temps'
		ordering = ['-uploaded_at']

	def __str__(self):
		prof = getattr(self.professor, 'get_full_name', None)
		if callable(prof):
			name = self.professor.get_full_name() or getattr(self.professor, 'email', '')
		else:
			name = getattr(self.professor, 'email', '')
		return f"Timetable {name} ({self.uploaded_at:%Y-%m-%d})"

class Course(models.Model):
	"""Un cours créé par un professeur.

	Champs principaux extraits du template `ajouter-cours.html` :
	- nom, nombre d'heures, nombre de séances
	- relation vers l'utilisateur professeur
	- timestamps
	"""
	name = models.CharField('nom', max_length=255)
	hours = models.PositiveIntegerField("nombre_d_heures")
	sessions = models.PositiveIntegerField("nombre_de_seances")
	professor = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name='courses',
		verbose_name='professeur'
	)
	is_published = models.BooleanField('publié', default=False)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)
	# Marque si le cours est terminé (plus modifiable)
	finished = models.BooleanField('terminé', default=False)
	finished_at = models.DateTimeField('date de fin', null=True, blank=True)

	# direct convenience M2M to users (students) through Enrollment
	students = models.ManyToManyField(settings.AUTH_USER_MODEL, through='Enrollment', related_name='enrolled_courses', blank=True)

	class Meta:
		verbose_name = 'cours'
		verbose_name_plural = 'cours'
		ordering = ['-created_at']

	def __str__(self):
		return f"{self.name} ({self.professor})"


class Chapter(models.Model):
	"""Chapitre d'un cours, avec un ordre permettant de conserver la position."""
	course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='chapters')
	order = models.PositiveIntegerField('ordre', default=1)
	title = models.CharField('titre', max_length=255)
	# Statut de complétion du chapitre
	completed = models.BooleanField('complété', default=False)
	completed_at = models.DateTimeField('date de complétion', null=True, blank=True)

	class Meta:
		verbose_name = 'chapitre'
		verbose_name_plural = 'chapitres'
		ordering = ['order']

	def __str__(self):
		return f"{self.order} - {self.title}"


class Subtitle(models.Model):
	"""Sous-titre / sous-section d'un chapitre.

	Le template montre des sous-titres numérotés (ex: 1.1). On conserve
	un champ `order` pour la position et `title` pour le texte.
	"""
	chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name='subtitles')
	order = models.PositiveIntegerField('ordre', default=1)
	title = models.CharField('titre', max_length=255)

	class Meta:
		verbose_name = 'sous-titre'
		verbose_name_plural = 'sous-titres'
		ordering = ['order']

	def __str__(self):
		return f"{self.chapter.course.name} {self.chapter.order}.{self.order} - {self.title}"


class Enrollment(models.Model):
	"""Inscription d'un étudiant à un cours (ou ajout du cours au répertoire)."""
	course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
	student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments')
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ('course', 'student')
		verbose_name = 'inscription'
		verbose_name_plural = 'inscriptions'

	def __str__(self):
		return f"{self.student} -> {self.course}"

class Attendance(models.Model):
	"""Présence d'un étudiant pour une séance d'un cours (date-based)."""
	course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='attendances')
	student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='attendances')
	date = models.DateField()
	present = models.BooleanField(default=False)

	class Meta:
		unique_together = ('course', 'student', 'date')
		verbose_name = 'présence'
		verbose_name_plural = 'présences'

	def __str__(self):
		return f"{self.date} - {self.course} - {self.student} : {'P' if self.present else 'A'}"


class StudentProfile(models.Model):
	"""Profil spécifique pour un étudiant lié à l'utilisateur.

	On lie en one-to-one à `AUTH_USER_MODEL` pour réutiliser le compte
	principal (email, nom, mot de passe, rôle). Ici on ajoute des champs
	spécifiques tels que `classe` et `filiere` et une relation pratique
	ManyToMany vers les `Course` via le modèle `Enrollment`.
	"""
	user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
	classe = models.CharField('classe', max_length=100, blank=True, null=True)
	filiere = models.CharField('filière', max_length=150, blank=True, null=True)

	# NOTE: StudentProfile is linked one-to-one to User and stores extra fields.
	# The canonical link between students and courses is the `Enrollment` model
	# (which references `student` as a FK to the user). We do not maintain a
	# separate ManyToMany on StudentProfile to avoid duplication — use
	# Course.students / Enrollment instead.

	def __str__(self):
		return f"{self.user.get_full_name() or self.user.email}"


class AttendanceSession(models.Model):
	"""Represente une séance (date) pour un cours et si elle est fermée.

	Quand une séance est "terminée", les présences de cette date deviennent
	immuables via l'API (`mark_attendance` refusera les écritures).
	"""
	course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='attendance_sessions')
	date = models.DateField()
	finished = models.BooleanField(default=False)
	finished_at = models.DateTimeField(null=True, blank=True)

	class Meta:
		unique_together = ('course', 'date')
		verbose_name = 'séance'
		verbose_name_plural = 'séances'

	def __str__(self):
		return f"Séance {self.course.name} - {self.date} - {'fermée' if self.finished else 'ouverte'}"
