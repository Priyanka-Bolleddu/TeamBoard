from django.db.models import Count
from .models import QueryLog
from .permissions import IsAdminUser

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import RegisterSerializer
from django.db.models import Q
from django.db import transaction

from rest_framework.permissions import IsAuthenticated

from .models import KBEntry, QueryLog
from .serializers import KBEntrySerializer


class RegisterView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        serializer = RegisterSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        data = serializer.validated_data

        with transaction.atomic():

            user = User.objects.create_user(
                username=data['username'],
                password=data['password'],
                email=data['email']
            )

            # The post_save signal automatically creates Company.
            company = user.company

            company.company_name = data['company_name']
            company.save(update_fields=['company_name'])

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "username": user.username,
                "company_name": company.company_name,
                "api_key": company.api_key,
                "access": str(refresh.access_token)
            },
            status=status.HTTP_201_CREATED
        )
    
class LoginView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response(
                {
                    "error": "Username and password are required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(
            username=username,
            password=password
        )

        if user is None:
            return Response(
                {
                    "error": "Invalid username or password."
                },
                status=status.HTTP_401_UNAUTHORIZED
            )

        company = user.company

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "access": str(refresh.access_token),
                "company_name": company.company_name,
                "api_key": company.api_key
            },
            status=status.HTTP_200_OK
        )
class KBQueryView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        search_term = request.data.get('search', '')

        if not isinstance(search_term, str):
            return Response(
                {
                    "error": "Search must be a string."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        search_term = search_term.strip()

        if not search_term:
            return Response(
                {
                    "error": "Search field cannot be empty."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if len(search_term) > 255:
            return Response(
                {
                    "error": "Search term cannot exceed 255 characters."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        company = request.user.company

        with transaction.atomic():

            results = list(
                KBEntry.objects.filter(
                    Q(question__icontains=search_term) |
                    Q(answer__icontains=search_term)
                ).order_by('id')
            )

            results_count = len(results)

            QueryLog.objects.create(
                company=company,
                search_term=search_term,
                results_count=results_count
            )

            serializer = KBEntrySerializer(
                results,
                many=True
            )

            response_data = {
                "search": search_term,
                "count": results_count,
                "results": serializer.data
            }

        return Response(
            response_data,
            status=status.HTTP_200_OK
        )    

class UsageSummaryView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):

        total_queries = QueryLog.objects.aggregate(
            total=Count('id')
        )['total']

        active_companies = (
            QueryLog.objects
            .values('company')
            .distinct()
            .count()
        )

        top_search_terms = (
            QueryLog.objects
            .values('search_term')
            .annotate(count=Count('id'))
            .order_by('-count')[:5]
        )

        return Response(
            {
                "total_queries": total_queries,
                "active_companies": active_companies,
                "top_search_terms": list(top_search_terms)
            },
            status=status.HTTP_200_OK
        )