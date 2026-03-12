from rest_framework import viewsets
from .models import User
from .serializers import UserSerializer
from rest_framework.permissions import IsAuthenticated

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]  # Only logged-in users

    def get_serializer_context(self):
        # Pass request to serializer for role checks
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context