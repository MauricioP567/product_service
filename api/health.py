from django.db import connection
from django.db.utils import OperationalError
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status


@api_view(['GET'])
def health_check(request):
    """
    Health check que verifica la conexión a PostgreSQL.
    Retorna 200 si la DB responde, 503 si falla.
    """
    db_status = "ok"
    db_error = None
    http_status = status.HTTP_200_OK

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1;")
            cursor.fetchone()
    except OperationalError as e:
        db_status = "down"
        db_error = str(e)
        http_status = status.HTTP_503_SERVICE_UNAVAILABLE

    payload = {
        "status": "healthy" if db_status == "ok" else "unhealthy",
        "service": "product_service",
        "database": {
            "status": db_status,
            "error": db_error
        }
    }

    return Response(payload, status=http_status)