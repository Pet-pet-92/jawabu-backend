from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def deputy_dashboard(request):
    if getattr(request.user, "role", None) not in (None, "", "deputy_principal") and not request.user.is_staff:
        return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

    data = {
        "disciplineStats": {
            "activeCases": 24,
            "resolvedToday": 8,
            "pendingReview": 12,
            "suspensions": 5,
            "counselingSessions": 18,
            "repeatOffenders": 7,
        },
        "weeklyCases": [
            {"day": "Mon", "minor": 5, "major": 2, "resolved": 4},
            {"day": "Tue", "minor": 7, "major": 3, "resolved": 6},
            {"day": "Wed", "minor": 4, "major": 1, "resolved": 5},
            {"day": "Thu", "minor": 8, "major": 4, "resolved": 7},
            {"day": "Fri", "minor": 6, "major": 2, "resolved": 8},
        ],
        "offenseTypes": [
            {"name": "Truancy", "value": 35, "color": "#3B82F6"},
            {"name": "Bullying", "value": 25, "color": "#EF4444"},
            {"name": "Disruption", "value": 20, "color": "#F59E0B"},
            {"name": "Uniform", "value": 15, "color": "#10B981"},
            {"name": "Other", "value": 5, "color": "#8B5CF6"},
        ],
        "recentCases": [
            {
                "id": 1,
                "student": "James Wilson",
                "grade": "11A",
                "offense": "Bullying",
                "date": "2024-03-15",
                "severity": "High",
                "status": "Investigation",
                "assignedTo": "Dr. Martinez",
            },
            {
                "id": 2,
                "student": "Sarah Chen",
                "grade": "10B",
                "offense": "Truancy",
                "date": "2024-03-15",
                "severity": "Medium",
                "status": "Pending Review",
                "assignedTo": "Ms. Thompson",
            },
            {
                "id": 3,
                "student": "Michael Brown",
                "grade": "12C",
                "offense": "Class Disruption",
                "date": "2024-03-14",
                "severity": "Low",
                "status": "Resolved",
                "assignedTo": "Dr. Martinez",
            },
        ],
    }
    return Response(data, status=status.HTTP_200_OK)

