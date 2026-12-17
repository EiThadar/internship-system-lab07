from rest_framework import generics
from rest_framework.authentication import BasicAuthentication, SessionAuthentication
from rest_framework.permissions import IsAuthenticated

from accounts.models import InternshipRequest
from .serializers import InternshipRequestSerializer

class InternshipRequestListCreateView(generics.ListCreateAPIView):
    authentication_classes = [BasicAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        requests = InternshipRequest.objects.filter(student=self.request.user)
        requested_status = self.request.query_params.get("status", "").strip()
        
        if requested_status:
            requests = requests.filter(status__iexact=requested_status)

        return requests

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    authentication_classes = [BasicAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        return InternshipRequest.objects.filter(student=self.request.user)