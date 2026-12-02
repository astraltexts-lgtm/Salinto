from django.db.models import Avg
from django.shortcuts import render

from home.models import Company, Review, SalaryEntry


def landing_view(request):
    """
    Public marketing landing page. No login required.

    Pulls real aggregate data for the salary panel, but degrades to an
    empty state if the database is unreachable so the page always loads.
    """
    context = {
        'salary_rows': [],
        'company_count': 0,
        'review_count': 0,
        'salary_count': 0,
    }

    try:
        context['company_count'] = Company.objects.count()
        context['review_count'] = Review.objects.count()
        context['salary_count'] = SalaryEntry.objects.count()
        context['salary_rows'] = list(
            SalaryEntry.objects
            .values('job_title', 'company__name', 'company__location')
            .annotate(avg_salary=Avg('monthly_salary'))
            .order_by('-avg_salary')[:4]
        )
    except Exception:
        # Keep the public landing page up even if the database is unreachable.
        pass

    return render(request, 'landing/landing.html', context)
