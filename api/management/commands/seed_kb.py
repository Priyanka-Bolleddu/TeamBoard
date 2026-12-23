from django.core.management.base import BaseCommand

from api.models import KBEntry


class Command(BaseCommand):

    help = "Seed the knowledge base with technical Q&A entries"

    def handle(self, *args, **kwargs):

        entries = [

            {
                "question": "What is Django?",
                "answer": "Django is a high-level Python web framework used to build secure and scalable web applications.",
                "category": "framework"
            },

            {
                "question": "What is Django REST Framework?",
                "answer": "Django REST Framework is a toolkit used to build REST APIs with Django.",
                "category": "framework"
            },

            {
                "question": "What is a REST API?",
                "answer": "A REST API allows applications to communicate using HTTP methods such as GET, POST, PUT and DELETE.",
                "category": "api"
            },

            {
                "question": "What is JWT authentication?",
                "answer": "JWT authentication uses JSON Web Tokens to verify users and securely access protected API endpoints.",
                "category": "api"
            },

            {
                "question": "What is PostgreSQL?",
                "answer": "PostgreSQL is an open-source relational database management system.",
                "category": "database"
            },

            {
                "question": "What is select_related in Django?",
                "answer": "select_related optimizes Django ORM queries by fetching related objects using SQL JOIN operations.",
                "category": "database"
            },

            {
                "question": "What is prefetch_related in Django?",
                "answer": "prefetch_related improves Django ORM performance by fetching related objects using separate queries.",
                "category": "database"
            },

            {
                "question": "What is transaction.atomic in Django?",
                "answer": "transaction.atomic ensures that database operations execute together as one transaction.",
                "category": "database"
            },

            {
                "question": "What are Q objects in Django?",
                "answer": "Q objects allow complex database queries using AND, OR and NOT conditions in Django ORM.",
                "category": "database"
            },

            {
                "question": "What is cloud computing?",
                "answer": "Cloud computing provides computing resources such as servers, storage and databases over the internet.",
                "category": "cloud"
            },

            {
                "question": "What is AWS?",
                "answer": "Amazon Web Services is a cloud computing platform offering infrastructure and managed services.",
                "category": "cloud"
            },

            {
                "question": "What is API authentication?",
                "answer": "API authentication verifies the identity of clients accessing protected API resources.",
                "category": "api"
            }

        ]

        created_count = 0

        for entry in entries:

            obj, created = KBEntry.objects.get_or_create(
                question=entry["question"],
                defaults={
                    "answer": entry["answer"],
                    "category": entry["category"]
                }
            )

            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully created {created_count} KB entries!"
            )
        )