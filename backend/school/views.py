from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

@api_view(['GET'])
@permission_classes([AllowAny])
def student_list(request):
    return Response({
        "status": "success",
        "message": "VMHS ERP Backend Connected Successfully!"
    })