from rest_framework.permissions import BasePermission


def _get_user_model():
    from apps.users.models import User
    return User


class IsAuthenticated(BasePermission):
    def has_permission(self, request, view):
        User = _get_user_model()
        return isinstance(request.user, User)


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        User = _get_user_model()
        if not isinstance(request.user, User):
            return False
        return bool(request.user.role and request.user.role.name == 'admin')


def ElementPermission(element_name: str, action: str):
    class _Permission(BasePermission):
        def has_permission(self, request, view):
            from apps.access_control.models import AccessRoleRule, BusinessElement
            User = _get_user_model()

            if not isinstance(request.user, User) or not request.user.role:
                return False

            try:
                element = BusinessElement.objects.get(name=element_name)
                rule = AccessRoleRule.objects.get(role=request.user.role, element=element)
            except Exception:
                return False

            action_map = {
                'read': rule.read_permission or rule.read_all_permission,
                'create': rule.create_permission,
                'update': rule.update_permission or rule.update_all_permission,
                'delete': rule.delete_permission or rule.delete_all_permission,
            }
            return action_map.get(action, False)

        def has_object_permission(self, request, view, obj):
            from apps.access_control.models import AccessRoleRule, BusinessElement
            User = _get_user_model()

            if not isinstance(request.user, User) or not request.user.role:
                return False

            try:
                element = BusinessElement.objects.get(name=element_name)
                rule = AccessRoleRule.objects.get(role=request.user.role, element=element)
            except Exception:
                return False

            owner_id = getattr(obj, 'user_id', None)
            is_owner = owner_id == request.user.id if owner_id is not None else False

            action_map = {
                'read': rule.read_all_permission or (rule.read_permission and is_owner),
                'update': rule.update_all_permission or (rule.update_permission and is_owner),
                'delete': rule.delete_all_permission or (rule.delete_permission and is_owner),
                'create': rule.create_permission,
            }
            return action_map.get(action, False)

    _Permission.__name__ = f'{element_name.capitalize()}{action.capitalize()}Permission'
    return _Permission
