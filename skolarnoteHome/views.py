from django.shortcuts import render, redirect, get_object_or_404
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse, HttpResponseBadRequest
import json
from django.utils import timezone

# Create your views here.
from accounts.models import CustomUser
from .models import Course, Chapter, Subtitle, Enrollment, Attendance, AttendanceSession, StudentProfile, Assignment
from .models import Timetable
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.contrib import messages
import logging
logger = logging.getLogger(__name__)


def dashboard_view(request):
    """Page réservée aux professeurs uniquement."""
    if not request.user.is_authenticated:
        return redirect('login')

    # Vérifie le rôle de l'utilisateur en utilisant la constante du modèle
    user_role = getattr(request.user, 'role', None)
    if user_role != CustomUser.PROFESSEUR:
        raise PermissionDenied("Accès réservé aux professeurs")

    # Si c'est bien un professeur, affiche la page dashboard
    # Nombre de cours enseignés
    course_count = Course.objects.filter(professor=request.user).count()

    # Récupérer les étudiants inscrits aux cours du professeur (unique)
    enrollments = Enrollment.objects.filter(course__professor=request.user).select_related('student')
    students_map = {}
    for en in enrollments:
        s = en.student
        if s.id in students_map:
            continue
        profile = getattr(s, 'student_profile', None)
        # build a display name that works with your CustomUser fields
        full_name = ''
        try:
            full_name = s.get_full_name() or ''
        except Exception:
            full_name = ''

        if not full_name:
            # try common alternative field names used in the project
            prenom = getattr(s, 'prenom', '') or getattr(s, 'first_name', '') or ''
            nom = getattr(s, 'nom', '') or getattr(s, 'last_name', '') or ''
            full_name = (prenom + ' ' + nom).strip()

        students_map[s.id] = {
            'display_name': full_name,
            'classe': getattr(profile, 'classe', '') if profile else '',
            'filiere': getattr(profile, 'filiere', '') if profile else '',
            'email': getattr(s, 'email', '') or '',
        }

    students = list(students_map.values())

    # Nombre de classes distinctes (non vides)
    classes = set([stu['classe'] for stu in students if stu['classe']])
    classes_count = len(classes)

    return render(request, 'dashboard.html', {
        'user': request.user,
        'course_count': course_count,
        'classes_count': classes_count,
        'students': students,
    })


def add_cours_view(request):
    """Page pour ajouter un cours, réservée aux professeurs."""
    if not request.user.is_authenticated:
        return redirect('login')

    # Vérifier le rôle
    if getattr(request.user, 'role', None) != CustomUser.PROFESSEUR:
        raise PermissionDenied("Accès réservé aux professeurs")

    if request.method == 'POST':
        # On supporte deux modes d'envoi : formulaire classique (request.POST)
        # ou JSON dans le body (AJAX). Le template peut être adapté pour
        # envoyer un JSON 'chapters' contenant la structure des chapitres.
        # Récupération des champs principaux
        name = request.POST.get('name') or request.POST.get('courseName')
        hours = request.POST.get('hours') or request.POST.get('courseHours')
        sessions = request.POST.get('sessions') or request.POST.get('courseSessions')

        chapters = []
        # Si le client envoie un champ 'chapters' JSON
        chapters_raw = request.POST.get('chapters')
        if chapters_raw:
            try:
                chapters = json.loads(chapters_raw)
            except Exception:
                chapters = []

        # Si fields manquants, essayer de parser le body JSON
        if not (name and hours and sessions):
            try:
                payload = json.loads(request.body.decode() or '{}')
            except Exception:
                payload = {}
            name = name or payload.get('name')
            hours = hours or payload.get('hours')
            sessions = sessions or payload.get('sessions')
            if not chapters and payload.get('chapters'):
                chapters = payload.get('chapters')

        if not name or hours is None or sessions is None:
            return HttpResponseBadRequest('Champs requis manquants: name, hours, sessions')

        try:
            hours = int(hours)
            sessions = int(sessions)
        except Exception:
            return HttpResponseBadRequest('`hours` et `sessions` doivent être des entiers')

        # Créer le cours et les chapitres / sous-titres
        course = Course.objects.create(
            name=name,
            hours=hours,
            sessions=sessions,
            professor=request.user,
            is_published=True,
        )

        for idx, ch in enumerate(chapters, start=1):
            # ch peut être un dict {title:..., subtitles:[...]}
            if isinstance(ch, dict):
                c_title = ch.get('title') or ch.get('chapter_title') or f'Chapitre {idx}'
                subs = ch.get('subtitles') or []
            else:
                c_title = str(ch)
                subs = []

            chapter = Chapter.objects.create(course=course, order=idx, title=c_title)
            for sidx, s in enumerate(subs, start=1):
                if isinstance(s, dict):
                    s_title = s.get('title') or f'Sous-titre {sidx}'
                else:
                    s_title = str(s)
                Subtitle.objects.create(chapter=chapter, order=sidx, title=s_title)

        # Si requête AJAX/JSON, renvoyer JSON
        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.content_type == 'application/json':
            return JsonResponse({'status': 'ok', 'course_id': course.id})

        return redirect('dashboard')

    return render(request, 'ajouter-cours.html', {'user': request.user})


def mes_cours_view(request):
    """Affiche la liste des cours créés par le professeur connecté."""
    if not request.user.is_authenticated:
        return redirect('login')

    if getattr(request.user, 'role', None) != CustomUser.PROFESSEUR:
        raise PermissionDenied("Accès réservé aux professeurs")

    courses = Course.objects.filter(professor=request.user).prefetch_related('chapters__subtitles')

    return render(request, 'mes-cours.html', {'user': request.user, 'courses': courses})


def detail_cours_view(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    chapters = course.chapters.all().order_by('order')
    # is_prof: true si utilisateur connecté et a le rôle PROFESSEUR
    is_prof = False
    if request.user.is_authenticated:
        is_prof = getattr(request.user, 'role', '') == CustomUser.PROFESSEUR
    any_chapter_completed = chapters.filter(completed=True).exists()

    # construire students_with_att comme tu l'avais avant
    enrollments = Enrollment.objects.filter(course=course).select_related('student')
    students_with_att = []
    today = timezone.localdate()
    for en in enrollments:
        student = en.student
        att = Attendance.objects.filter(course=course, student=student, date=today).first()
        students_with_att.append({
            'student': student,
            'attendance': att,
            'classe': getattr(student, 'classe', ''),
            'filiere': getattr(student, 'filiere', ''),
        })

    context = {
        'course': course,
        'chapters': chapters,
        'is_prof': is_prof,
        'any_chapter_completed': any_chapter_completed,
        'students_with_att': students_with_att,
    }
    return render(request, 'detail-cours.html', context)


from django.views.decorators.http import require_POST
from django.utils import timezone
import json


@require_POST
def toggle_chapter_completion(request, course_id, chapter_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'auth_required'}, status=403)

    course = Course.objects.filter(id=course_id).first()
    if not course:
        return JsonResponse({'error': 'not_found'}, status=404)

    if course.finished:
        return JsonResponse({'error': 'course_finished'}, status=400)

    if course.professor != request.user:
        return JsonResponse({'error': 'permission_denied'}, status=403)

    chapter = Chapter.objects.filter(id=chapter_id, course=course).first()
    if not chapter:
        return JsonResponse({'error': 'chapter_not_found'}, status=404)

    try:
        payload = json.loads(request.body.decode() or '{}')
    except Exception:
        payload = {}

    completed = payload.get('completed')
    if completed is None:
        return JsonResponse({'error': 'missing_completed'}, status=400)

    if completed:
        chapter.completed = True
        chapter.completed_at = timezone.now()
    else:
        chapter.completed = False
        chapter.completed_at = None

    chapter.save()
    return JsonResponse({'status': 'ok', 'chapter_id': chapter.id, 'completed': chapter.completed})


@require_POST
def mark_attendance(request, course_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'auth_required'}, status=403)

    course = Course.objects.filter(id=course_id).first()
    if not course:
        return JsonResponse({'error': 'not_found'}, status=404)

    if course.finished:
        return JsonResponse({'error': 'course_finished'}, status=400)

    if course.professor != request.user:
        return JsonResponse({'error': 'permission_denied'}, status=403)

    try:
        payload = json.loads(request.body.decode() or '{}')
    except Exception:
        # be tolerant: fall back to form-encoded POST or empty payload instead
        payload = {}
        # if client sent attendances in POST form field, try to parse it
        try:
            raw = request.POST.get('attendances')
            if raw:
                payload['attendances'] = json.loads(raw)
        except Exception:
            pass

        # (previously a misplaced nested view definition was here)
    # payload expected: {attendances: [{student_id: X, present: true}, ...], date: 'YYYY-MM-DD'}
    attendances = payload.get('attendances', [])
    date = payload.get('date')
    if date:
        try:
            date = timezone.datetime.fromisoformat(date).date()
        except Exception:
            date = timezone.localdate()
    else:
        date = timezone.localdate()

    # vérifier si la séance est fermée
    session = AttendanceSession.objects.filter(course=course, date=date).first()
    if session and session.finished:
        return JsonResponse({'error': 'session_finished'}, status=400)

    created = []
    for a in attendances:
        sid = a.get('student_id')
        pres = bool(a.get('present'))
        if sid is None:
            continue
        Attendance.objects.update_or_create(course=course, student_id=sid, date=date, defaults={'present': pres})
        created.append({'student_id': sid, 'present': pres})

    return JsonResponse({'status': 'ok', 'saved': created})


@require_POST
def finish_session(request, course_id):
    """Termine une séance (pour la date fournie ou aujourd'hui) sans clore le cours.

    Crée un AttendanceSession pour la date et marque `finished=True`.
    Assure aussi que toutes les présences pour les étudiants inscrits existent.
    """
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'auth_required'}, status=403)

    course = Course.objects.filter(id=course_id).first()
    if not course:
        return JsonResponse({'error': 'not_found'}, status=404)

    if course.professor != request.user:
        return JsonResponse({'error': 'permission_denied'}, status=403)

    try:
        payload = json.loads(request.body.decode() or '{}')
    except Exception:
        payload = {}

    date = payload.get('date')
    if date:
        try:
            date = timezone.datetime.fromisoformat(date).date()
        except Exception:
            date = timezone.localdate()
    else:
        date = timezone.localdate()

    session, created = AttendanceSession.objects.get_or_create(course=course, date=date)
    if session.finished:
        return JsonResponse({'status': 'already_finished'})

    # ensure attendance exists for all enrolled students
    enrolled_ids = list(course.enrollments.values_list('student_id', flat=True))
    provided = {int(a.get('student_id')): bool(a.get('present')) for a in (payload.get('attendances') or []) if a.get('student_id')}
    for sid in enrolled_ids:
        pres = provided.get(sid, False)
        Attendance.objects.update_or_create(course=course, student_id=sid, date=date, defaults={'present': pres})

    session.finished = True
    session.finished_at = timezone.now()
    session.save()

    return JsonResponse({'status': 'ok', 'session_date': str(date)})


@require_POST
def finish_course_view(request, course_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'auth_required'}, status=403)

    course = Course.objects.filter(id=course_id).first()
    if not course:
        return JsonResponse({'error': 'not_found'}, status=404)

    if course.professor != request.user:
        return JsonResponse({'error': 'permission_denied'}, status=403)

    if course.finished:
        return JsonResponse({'status': 'already_finished'})

    # Optionally receive attendances in payload
    try:
        payload = json.loads(request.body.decode() or '{}')
    except Exception:
        payload = {}

    attendances = payload.get('attendances', [])
    today = timezone.localdate()
    # ensure attendance exists for all enrolled students
    enrolled_ids = list(course.enrollments.values_list('student_id', flat=True))
    provided = {int(a.get('student_id')): bool(a.get('present')) for a in attendances if a.get('student_id')}
    for sid in enrolled_ids:
        pres = provided.get(sid, False)
        Attendance.objects.update_or_create(course=course, student_id=sid, date=today, defaults={'present': pres})

    course.finished = True
    course.finished_at = timezone.now()
    course.save()

    return JsonResponse({'status': 'ok', 'course_id': course.id})


def progDevoir_view(request):
    """Affiche la page de programmation des devoirs."""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if getattr(request.user, 'role', None) != CustomUser.PROFESSEUR:
        raise PermissionDenied("Accès réservé aux professeurs")
    
    # Fournir la liste des cours du professeur
    courses = Course.objects.filter(professor=request.user)
    
    if request.method == 'POST':
        logger.info("=== DÉBUT TRAITEMENT POST ===")
        logger.info(f"POST data: {request.POST}")
        
        # Récupération des données
        name = request.POST.get('devoirName', '').strip()
        course_id = request.POST.get('courseConcerne')
        assignment_type = request.POST.get('typeDevoir', 'aRendre')
        details = request.POST.get('detailsDevoir', '').strip()
        echeance = request.POST.get('echeanceDate')
        compo = request.POST.get('compoDate')
        
        logger.info(f"Données récupérées: name={name}, course_id={course_id}, type={assignment_type}")
        logger.info(f"Dates: echeance={echeance}, compo={compo}")
        
        # Fonction de parsing des datetime
        def _parse_dt(val):
            if not val:
                return None
            try:
                # Essayer différents formats
                logger.info(f"Parsing date: {val}")
                
                # Format HTML5 datetime-local: "YYYY-MM-DDTHH:MM"
                if 'T' in val:
                    dt = timezone.datetime.strptime(val, '%Y-%m-%dT%H:%M')
                else:
                    dt = timezone.datetime.fromisoformat(val)
                
                # Rendre timezone-aware si nécessaire
                if settings.USE_TZ and timezone.is_naive(dt):
                    dt = timezone.make_aware(dt, timezone.get_current_timezone())
                
                logger.info(f"Date parsée avec succès: {dt}")
                return dt
            except Exception as e:
                logger.error(f"ERREUR parsing date {val}: {e}", exc_info=True)
                return None
        
        due_dt = _parse_dt(echeance) if assignment_type == 'aRendre' else None
        compo_dt = _parse_dt(compo) if assignment_type == 'enClasse' else None
        
        # Validation des champs requis
        errors = []
        
        if not name:
            errors.append('Le nom du devoir est requis')
        
        if not course_id:
            errors.append('Veuillez sélectionner un cours')
        
        if not details:
            errors.append('Les détails du devoir sont requis')
        
        # Validation de la date selon le type
        if assignment_type == 'aRendre' and not due_dt:
            errors.append('La date d\'échéance est requise pour un devoir à rendre')
        
        if assignment_type == 'enClasse' and not compo_dt:
            errors.append('La date de composition est requise pour une composition en classe')
        
        if errors:
            logger.warning(f"Erreurs de validation: {errors}")
            for error in errors:
                messages.error(request, error)
            return render(request, 'programmer-devoir.html', {
                'user': request.user, 
                'courses': courses
            })
        
        # Vérification que le cours appartient bien au professeur
        try:
            course = Course.objects.get(id=course_id, professor=request.user)
            logger.info(f"Cours trouvé: {course.name}")
        except Course.DoesNotExist:
            logger.error(f"Cours non trouvé: id={course_id}")
            messages.error(request, 'Cours invalide ou non autorisé')
            return render(request, 'programmer-devoir.html', {
                'user': request.user, 
                'courses': courses
            })
        
        # Création du devoir
        try:
            logger.info("Création du devoir...")
            assignment = Assignment.objects.create(
                name=name,
                course=course,
                created_by=request.user,
                assignment_type=assignment_type,
                due_date=due_dt,
                compo_date=compo_dt,
                details=details,
            )
            
            logger.info(f"✅ Devoir créé: ID={assignment.id}, Name={assignment.name}")
            
            # Récupération des étudiants inscrits
            enrollments = Enrollment.objects.filter(course=course).select_related('student')
            recipients = [en.student.email for en in enrollments if en.student and en.student.email]
            
            logger.info(f"Étudiants trouvés: {len(enrollments)}, Emails valides: {len(recipients)}")
            logger.info(f"Liste des emails: {recipients}")
            
            if not recipients:
                messages.warning(request, f'✅ Devoir créé avec succès, mais aucun étudiant inscrit au cours "{course.name}"')
                return redirect('prog_devoir')
            
            # Préparation de l'email
            subject = f"Nouveau devoir : {assignment.name}"
            
            # Date formatée pour l'email texte
            if assignment_type == 'aRendre':
                date_info = f"Date d'échéance : {due_dt.strftime('%d/%m/%Y à %H:%M')}"
            else:
                date_info = f"Date de composition : {compo_dt.strftime('%d/%m/%Y à %H:%M')}"
            
            # Contenu texte simple (fallback pour clients email sans HTML)
            text_content = f"""
Bonjour,

Un nouveau devoir a été programmé pour le cours : {course.name}

Devoir : {assignment.name}
Type : {'À rendre' if assignment_type == 'aRendre' else 'Composition en classe'}
{date_info}

Détails :
{assignment.details}

Cordialement,
{request.user.get_full_name() or request.user.email}
            """.strip()
            
            logger.info("Préparation du contenu HTML...")
            
            # Contenu HTML depuis le template
            try:
                html_content = render_to_string('emails/devoir_notification.html', {
                    'assignment': assignment,
                    'course': course,
                    'professor': request.user,
                })
                logger.info("✅ Template HTML rendu avec succès")
            except Exception as e:
                logger.error(f"❌ Erreur lors du rendu du template email: {e}", exc_info=True)
                html_content = None
            
            # Envoi des emails
            logger.info(f"Envoi des emails à {len(recipients)} destinataires...")
            sent = 0
            failed = 0
            
            for email in recipients:
                try:
                    logger.info(f"Envoi email à: {email}")
                    msg = EmailMultiAlternatives(
                        subject, 
                        text_content, 
                        settings.DEFAULT_FROM_EMAIL, 
                        [email]
                    )
                    if html_content:
                        msg.attach_alternative(html_content, 'text/html')
                    msg.send()
                    sent += 1
                    logger.info(f"✅ Email envoyé avec succès à {email}")
                except Exception as e:
                    failed += 1
                    logger.error(f"❌ Erreur envoi email à {email}: {e}", exc_info=True)
            
            # Mise à jour du statut de notification
            if sent > 0:
                assignment.notification_sent = True
                assignment.sent_at = timezone.now()
                assignment.save()
                logger.info(f"Statut notification mis à jour: sent={sent}, failed={failed}")
                
                messages.success(
                    request, 
                    f'✅ Devoir créé avec succès ! {sent} email(s) envoyé(s) sur {len(recipients)} étudiant(s).'
                )
            else:
                messages.warning(
                    request, 
                    f'⚠️ Devoir créé, mais aucun email n\'a pu être envoyé ({failed} échec(s)).'
                )
            
            logger.info("=== FIN TRAITEMENT POST (SUCCÈS) ===")
            return redirect('prog_devoir')
            
        except Exception as e:
            logger.error(f"❌ ERREUR CRITIQUE lors de la création du devoir: {e}", exc_info=True)
            messages.error(request, f'❌ Erreur lors de la création du devoir : {str(e)}')
            return render(request, 'programmer-devoir.html', {
                'user': request.user, 
                'courses': courses
            })
    
    # GET request
    return render(request, 'programmer-devoir.html', {
        'user': request.user, 
        'courses': courses
    })


def emploi_temps_view(request):
    """Affiche les emplois du temps du professeur connecté (depuis la base)."""
    if not request.user.is_authenticated:
        return redirect('login')

    if getattr(request.user, 'role', None) != CustomUser.PROFESSEUR:
        raise PermissionDenied("Accès réservé aux professeurs")

    # récupérer les emplois du temps appartenant au professeur
    timetables = Timetable.objects.filter(professor=request.user)

    return render(request, 'emploi-temps.html', {
        'user': request.user,
        'timetables': timetables,
    })

