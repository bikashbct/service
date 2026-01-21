from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from my_project.admindashboard.services import get_metrics
from my_project.admindashboard.services import get_recent_activity
from my_project.admindashboard.services import get_system_health
from my_project.users.permissions import IsAdmin


@extend_schema(tags=["Admin"])
class AdminDashboardView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        data = {
            "metrics": get_metrics(),
            "system_health": get_system_health(settings.BASE_DIR),
            "recent_activity": get_recent_activity(),
        }
        return Response(data)
