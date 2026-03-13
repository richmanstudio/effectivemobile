from rest_framework.viewsets import ModelViewSet

from core.permissions import IsAdmin

from .models import AccessRoleRule, BusinessElement, Role
from .serializers import AccessRoleRuleSerializer, BusinessElementSerializer, RoleSerializer


class RoleViewSet(ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAdmin]


class BusinessElementViewSet(ModelViewSet):
    queryset = BusinessElement.objects.all()
    serializer_class = BusinessElementSerializer
    permission_classes = [IsAdmin]


class AccessRoleRuleViewSet(ModelViewSet):
    queryset = AccessRoleRule.objects.select_related('role', 'element').all()
    serializer_class = AccessRoleRuleSerializer
    permission_classes = [IsAdmin]
