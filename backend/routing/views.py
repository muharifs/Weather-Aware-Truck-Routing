from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import PlanRequestSerializer
from .services import planner


@api_view(['GET'])
def health(request):
    return Response({'status': 'ok'})


class PlanRouteView(APIView):
    """POST /api/v1/routes/plan - plan weather-annotated routes."""

    def post(self, request):
        serializer = PlanRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(planner.plan_routes(serializer.to_request()))
