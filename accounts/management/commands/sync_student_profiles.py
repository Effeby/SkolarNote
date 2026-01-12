from django.core.management.base import BaseCommand

from accounts.models import CustomUser
from skolarnoteHome.models import StudentProfile


class Command(BaseCommand):
    help = 'Copy classe and filiere from CustomUser into StudentProfile for existing student users.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Do not save changes, only report what would be changed.',
        )

    def handle(self, *args, **options):
        dry_run = options.get('dry_run', False)
        qs = CustomUser.objects.filter(role=CustomUser.ETUDIANT)
        total = qs.count()
        updated = 0
        created = 0

        for u in qs:
            sp, sp_created = StudentProfile.objects.get_or_create(user=u)
            if sp_created:
                created += 1

            changed = False
            if (not sp.classe) and u.classe:
                changed = True
                if not dry_run:
                    sp.classe = u.classe

            if (not sp.filiere) and u.filiere:
                changed = True
                if not dry_run:
                    sp.filiere = u.filiere

            if changed and not dry_run:
                sp.save()
                updated += 1

            # Report progress periodically (optional)

        self.stdout.write(self.style.SUCCESS(
            f'Processed {total} student users. Created {created} profiles. Updated {updated} profiles.'
        ))
