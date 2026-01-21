from rest_framework.decorators import action
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.viewsets import ReadOnlyModelViewSet

from my_project.reporting.api.serializers import ReportSerializer
from my_project.reporting.models import Report
from my_project.reporting.services import ignore_report
from my_project.reporting.services import resolve_report
from my_project.users.permissions import IsActiveAccount
from my_project.users.permissions import IsAdmin


@extend_schema(tags=["Reports"])
class ReportViewSet(ModelViewSet):
    serializer_class = ReportSerializer
    permission_classes = [IsActiveAccount]

    def get_queryset(self):
        return Report.objects.filter(reported_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(reported_by=self.request.user)


@extend_schema(tags=["Admin", "Reports"])
class AdminReportViewSet(ReadOnlyModelViewSet):
    serializer_class = ReportSerializer
    queryset = Report.objects.select_related("content", "reported_by").all()
    permission_classes = [IsAdmin, IsActiveAccount]

    @action(detail=True, methods=["post"], permission_classes=[IsAdmin, IsActiveAccount])
    def resolve(self, request, pk=None):
        report = self.get_object()
        pause = request.data.get("pause_content", False)
        suspend_creator = request.data.get("suspend_creator", False)
        resolve_report(report, actor=request.user, pause=pause, suspend_creator=suspend_creator)
        return Response({"status": report.status})

    @action(detail=True, methods=["post"], permission_classes=[IsAdmin, IsActiveAccount])
    def ignore(self, request, pk=None):
        report = self.get_object()
        ignore_report(report, actor=request.user)
        return Response({"status": report.status})
