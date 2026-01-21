from django.db import transaction
from django.utils import timezone

from my_project.auditlog.services import record_activity
from my_project.contentapp.services import pause_content
from my_project.reporting.models import Report
from my_project.reporting.models import ReportStatus
from my_project.users.services import suspend_user


@transaction.atomic
def resolve_report(report: Report, actor, pause: bool = False, suspend_creator: bool = False) -> Report:
    report.status = ReportStatus.RESOLVED
    report.resolved_at = timezone.now()
    report.save(update_fields=["status", "resolved_at"])

    if pause:
        pause_content(report.content, actor=actor, reason="Paused due to report")
    if suspend_creator:
        suspend_user(report.content.creator, actor=actor, reason="Suspended due to report")

    record_activity(
        actor=actor,
        action="resolve_report",
        target=report,
        metadata={"pause": pause, "suspend_creator": suspend_creator},
    )
    return report


@transaction.atomic
def ignore_report(report: Report, actor) -> Report:
    report.status = ReportStatus.IGNORED
    report.resolved_at = timezone.now()
    report.save(update_fields=["status", "resolved_at"])
    record_activity(actor=actor, action="ignore_report", target=report)
    return report
