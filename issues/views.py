import json
from datetime import datetime
from pathlib import Path

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import (
    CriticalIssue,
    Issue,
    LowPriorityIssue,
    Reporter,
)

BASE_DIR = Path(__file__).resolve().parent.parent
ISSUES_FILE = BASE_DIR / "issues.json"
REPORTERS_FILE = BASE_DIR / "reporters.json"


def read_json(file_path):
    if not file_path.exists():
        return []

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def write_json(file_path, data):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def parse_json_body(request):
    try:
        return json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError("Invalid JSON body")


def next_id(records):
    return max((record["id"] for record in records), default=0) + 1


#csrf_exempt is used to bypass the csrf protection,
#it protects users from a malicious website making requests to Django application
@csrf_exempt
def reporters(request):
    if request.method == "GET":
        reporters_data = read_json(REPORTERS_FILE)
        reporter_id = request.GET.get("id")

        if reporter_id is not None:
            try:
                reporter_id = int(reporter_id)
            except ValueError:
                return JsonResponse(
                    {"error": "Invalid reporter ID"},
                    status=400,
                )

            for reporter in reporters_data:
                if reporter["id"] == reporter_id:
                    return JsonResponse(reporter, status=200)

            return JsonResponse(
                {"error": "Reporter not found"},
                status=404,
            )

        return JsonResponse(reporters_data, safe=False, status=200)

    if request.method == "POST":
        try:
            data = parse_json_body(request)

            reporter_id = data.get("id")
            if reporter_id is None:
                reporter_id = next_id(read_json(REPORTERS_FILE))

            reporter = Reporter(
                reporter_id,
                data.get("name", ""),
                data.get("email", ""),
                data.get("team", ""),
            )
            reporter.validate()

            reporters_data = read_json(REPORTERS_FILE)

            if any(r["id"] == reporter.id for r in reporters_data):
                return JsonResponse(
                    {"error": "Reporter ID already exists"},
                    status=400,
                )

            reporters_data.append(reporter.to_dict())
            write_json(REPORTERS_FILE, reporters_data)

            return JsonResponse(
                reporter.to_dict(),
                status=201,
            )

        except ValueError as exc:
            return JsonResponse(
                {"error": str(exc)},
                status=400,
            )

    return JsonResponse(
        {"error": "Method not allowed"},
        status=405,
    )


@csrf_exempt
def issues(request):
    if request.method == "GET":
        issues_data = read_json(ISSUES_FILE)

        issue_id = request.GET.get("id")
        status_filter = request.GET.get("status")

        if issue_id is not None:
            try:
                issue_id = int(issue_id)
            except ValueError:
                return JsonResponse(
                    {"error": "Invalid issue ID"},
                    status=400,
                )

            for issue in issues_data:
                if issue["id"] == issue_id:
                    return JsonResponse(issue, status=200)

            return JsonResponse(
                {"error": "Issue not found"},
                status=404,
            )

        if status_filter is not None:
            if status_filter not in Issue.ALLOWED_STATUSES:
                return JsonResponse(
                    {
                        "error": (
                            "Invalid status. Allowed values: "
                            "open, in_progress, resolved, closed"
                        )
                    },
                    status=400,
                )

            filtered = [
                issue
                for issue in issues_data
                if issue["status"] == status_filter
            ]
            return JsonResponse(filtered, safe=False, status=200)

        return JsonResponse(issues_data, safe=False, status=200)

    if request.method == "POST":
        try:
            data = parse_json_body(request)
            issues_data = read_json(ISSUES_FILE)
            reporters_data = read_json(REPORTERS_FILE)

            issue_id = data.get("id")
            if issue_id is None:
                issue_id = next_id(issues_data)

            reporter_id = data.get("reporter_id")

            if reporter_id is None:
                return JsonResponse(
                    {"error": "reporter_id is required"},
                    status=400,
                )

            try:
                reporter_id = int(reporter_id)
            except (ValueError, TypeError):
                return JsonResponse(
                    {"error": "reporter_id must be an integer"},
                    status=400,
                )

            if not any(
                reporter["id"] == reporter_id
                for reporter in reporters_data
            ):
                return JsonResponse(
                    {"error": "Reporter not found"},
                    status=400,
                )

            if any(issue["id"] == issue_id for issue in issues_data):
                return JsonResponse(
                    {"error": "Issue ID already exists"},
                    status=400,
                )

            created_at = data.get(
                "created_at",
                str(datetime.now()),
            )

            priority = data.get("priority")

            if priority == "critical":
                issue = CriticalIssue(
                    issue_id,
                    data.get("title", ""),
                    data.get("description", ""),
                    data.get("status"),
                    priority,
                    reporter_id,
                    created_at,
                )
            elif priority == "low":
                issue = LowPriorityIssue(
                    issue_id,
                    data.get("title", ""),
                    data.get("description", ""),
                    data.get("status"),
                    priority,
                    reporter_id,
                    created_at,
                )
            else:
                issue = Issue(
                    issue_id,
                    data.get("title", ""),
                    data.get("description", ""),
                    data.get("status"),
                    priority,
                    reporter_id,
                    created_at,
                )

            issue.validate()

            response_data = issue.to_dict()
            response_data["message"] = issue.describe()

            issues_data.append(issue.to_dict())
            write_json(ISSUES_FILE, issues_data)

            return JsonResponse(response_data, status=201)

        except ValueError as exc:
            return JsonResponse(
                {"error": str(exc)},
                status=400,
            )

    return JsonResponse(
        {"error": "Method not allowed"},
        status=405,
    )
