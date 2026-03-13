from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AccessRoleRuleViewSet, BusinessElementViewSet, RoleViewSet

router = DefaultRouter(trailing_slash=False)
router.register('roles', RoleViewSet, basename='role')
router.register('elements', BusinessElementViewSet, basename='element')
router.register('access-rules', AccessRoleRuleViewSet, basename='access-rule')

urlpatterns = [
    path('', include(router.urls)),
]
