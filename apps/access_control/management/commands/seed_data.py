from django.core.management.base import BaseCommand

from apps.access_control.models import AccessRoleRule, BusinessElement, Role
from apps.users.models import User

ROLES = [
    {'name': 'admin', 'description': 'System administrator with full access'},
    {'name': 'manager', 'description': 'Manager with extended access to business objects'},
    {'name': 'user', 'description': 'Regular user with limited access'},
    {'name': 'guest', 'description': 'Guest with read-only access to public resources'},
]

ELEMENTS = [
    {'name': 'users', 'description': 'User accounts management'},
    {'name': 'products', 'description': 'Product catalog'},
    {'name': 'stores', 'description': 'Store locations'},
    {'name': 'orders', 'description': 'Customer orders'},
    {'name': 'access_rules', 'description': 'Access control rules management'},
]

# (read, read_all, create, update, update_all, delete, delete_all)
ACCESS_MATRIX = {
    'admin': {
        'users':        (True,  True,  True,  True,  True,  True,  True),
        'products':     (True,  True,  True,  True,  True,  True,  True),
        'stores':       (True,  True,  True,  True,  True,  True,  True),
        'orders':       (True,  True,  True,  True,  True,  True,  True),
        'access_rules': (True,  True,  True,  True,  True,  True,  True),
    },
    'manager': {
        'users':        (True,  True,  False, False, False, False, False),
        'products':     (True,  True,  True,  True,  True,  False, False),
        'stores':       (True,  True,  False, True,  False, False, False),
        'orders':       (True,  True,  True,  True,  True,  False, False),
        'access_rules': (False, False, False, False, False, False, False),
    },
    'user': {
        'users':        (True,  False, False, True,  False, True,  False),
        'products':     (True,  True,  False, False, False, False, False),
        'stores':       (True,  True,  False, False, False, False, False),
        'orders':       (True,  False, True,  True,  False, True,  False),
        'access_rules': (False, False, False, False, False, False, False),
    },
    'guest': {
        'users':        (False, False, False, False, False, False, False),
        'products':     (True,  True,  False, False, False, False, False),
        'stores':       (False, False, False, False, False, False, False),
        'orders':       (False, False, False, False, False, False, False),
        'access_rules': (False, False, False, False, False, False, False),
    },
}

TEST_USERS = [
    {
        'first_name': 'Admin',
        'last_name': 'System',
        'email': 'admin@example.com',
        'password': 'admin1234',
        'role': 'admin',
    },
    {
        'first_name': 'Ivan',
        'last_name': 'Ivanov',
        'email': 'manager@example.com',
        'password': 'manager1234',
        'role': 'manager',
    },
    {
        'first_name': 'Petr',
        'last_name': 'Petrov',
        'email': 'user@example.com',
        'password': 'user1234',
        'role': 'user',
    },
    {
        'first_name': 'Guest',
        'last_name': 'Guestov',
        'email': 'guest@example.com',
        'password': 'guest1234',
        'role': 'guest',
    },
]


class Command(BaseCommand):
    help = 'Seed database with roles, business elements, access rules and test users'

    def handle(self, *args, **options):
        self.stdout.write('Seeding roles...')
        roles = {}
        for role_data in ROLES:
            role, created = Role.objects.get_or_create(
                name=role_data['name'],
                defaults={'description': role_data['description']},
            )
            roles[role.name] = role
            if created:
                self.stdout.write(f'  Created role: {role.name}')

        self.stdout.write('Seeding business elements...')
        elements = {}
        for element_data in ELEMENTS:
            element, created = BusinessElement.objects.get_or_create(
                name=element_data['name'],
                defaults={'description': element_data['description']},
            )
            elements[element.name] = element
            if created:
                self.stdout.write(f'  Created element: {element.name}')

        self.stdout.write('Seeding access rules...')
        for role_name, element_rules in ACCESS_MATRIX.items():
            role = roles[role_name]
            for element_name, perms in element_rules.items():
                element = elements[element_name]
                read_p, read_all_p, create_p, update_p, update_all_p, delete_p, delete_all_p = perms
                AccessRoleRule.objects.update_or_create(
                    role=role,
                    element=element,
                    defaults={
                        'read_permission': read_p,
                        'read_all_permission': read_all_p,
                        'create_permission': create_p,
                        'update_permission': update_p,
                        'update_all_permission': update_all_p,
                        'delete_permission': delete_p,
                        'delete_all_permission': delete_all_p,
                    },
                )

        self.stdout.write('Seeding test users...')
        for user_data in TEST_USERS:
            if User.objects.filter(email=user_data['email']).exists():
                self.stdout.write(f'  Already exists: {user_data["email"]}')
                continue
            user = User(
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                email=user_data['email'],
                role=roles[user_data['role']],
            )
            user.set_password(user_data['password'])
            user.save()
            self.stdout.write(f'  Created user: {user.email}')

        self.stdout.write(self.style.SUCCESS('\nSeed data created successfully.'))
