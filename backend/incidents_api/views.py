from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import PredictSerializer
from .services import get_model, run_prediction


class HealthView(APIView):
    """GET /api/health/ -> {"status": "ok"}"""

    def get(self, request):
        return Response({"status": "ok"})


class InfoView(APIView):
    """GET /api/info/ -> description of the model and of the expected input."""

    def get(self, request):
        m = get_model()
        eig = m["eig"]
        cols = m["col_names"]
        return Response({
            "model": "Correspondence analysis (AFC) of neighbourhoods x incident types",
            "data": "SIMULATED data, 12 neighbourhoods of Yaounde (see data/README.md)",
            "expected_fields": {c: "number >= 0 (a count or a percentage)" for c in cols},
            "known_neighbourhoods": m["row_names"],
            "axes_retained": int(m["n_axes"]),
            "inertia_percent": [round(float(100 * e / eig.sum()), 1) for e in eig],
            "example_request": {c: v for c, v in zip(cols, [30, 10, 15, 55, 6, 9])},
        })


class MapView(APIView):
    """GET /api/map/ -> coordinates (axes 1-2) used to draw the factorial map."""

    def get(self, request):
        m = get_model()
        pct = [round(float(100 * e / m["eig"].sum()), 1) for e in m["eig"][:2]]
        points = lambda names, M: [  # noqa: E731
            {"name": n, "x": round(float(M[i, 0]), 4), "y": round(float(M[i, 1]), 4)}
            for i, n in enumerate(names)
        ]
        return Response({
            "neighbourhoods": points(m["row_names"], m["F"]),
            "incident_types": points(m["col_names"], m["G"]),
            "inertia_percent": pct,
        })


class PredictView(APIView):
    """POST /api/predict/ with a JSON body {"Theft": 30, ...} -> prediction."""

    def post(self, request):
        serializer = PredictSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"error": "Invalid input.", "details": serializer.errors},
                            status=status.HTTP_400_BAD_REQUEST)
        try:
            result = run_prediction(dict(serializer.validated_data))
        except ValueError as err:  # e.g. all counts equal to zero
            return Response({"error": str(err)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)
