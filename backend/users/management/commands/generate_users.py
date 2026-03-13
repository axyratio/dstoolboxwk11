from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from faker import Faker


class Command(BaseCommand):
    help = 'Generate n fake users using Faker library.'

    def add_arguments(self, parser):
        parser.add_argument(
            '-c',
            '--count',
            type=int,
            help='Number of users to create',
        )
        # optional role argument if custom user has roles
        parser.add_argument(
            '-r',
            '--role',
            type=str,
            help='Role to assign to all generated users (if applicable)',
        )

    def handle(self, *args, **options):
        count = options.get('count')
        role = options.get('role')
        fake = Faker()
        User = get_user_model()

        # if role provided, validate against model choices
        if role:
            choices = getattr(User, 'ROLE_CHOICES', None)
            if choices is not None:
                valid_roles = [c[0] for c in choices]
                if role not in valid_roles:
                    raise CommandError(f"Invalid role '{role}', must be one of {valid_roles}")

        created = 0
        for _ in range(count):
            username = fake.unique.user_name()
            print(f"Creating user: {username} with role: {role}")
            email = fake.unique.email()
            first_name = fake.first_name()
            last_name = fake.last_name()
            password = 'password'  # default password for all fake users

            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                password=password,
            )
            if role and hasattr(user, 'role'):
                user.role = role
                user.save()

            created += 1

        self.stdout.write(self.style.SUCCESS(f'Successfully created {created} user(s)'))
