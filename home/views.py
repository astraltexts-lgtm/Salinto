from django.contrib.auth.decorators import login_required
from django.db import models
from django.db.models import Count, Subquery
from django.shortcuts import render

from .models import (
    Company,
    CompanyFollow,
    Industry,
    Review,
    SalaryEntry,
)


@login_required(login_url='login:login')
def home_view(request):
    """
    Home Screen slice: Philippine workplace transparency directory.
    Queries Supabase PostgreSQL for companies with search, industry filtering, and sorting.
    """
    query = request.GET.get('q', '').strip()
    selected_industry = request.GET.get('industry', '').strip()
    min_rating = request.GET.get('min_rating', '').strip()
    has_reviews = request.GET.get('has_reviews', '').strip()
    has_salaries = request.GET.get('has_salaries', '').strip()
    work_setup = request.GET.get('work_setup', '').strip()
    sort_by = request.GET.get('sort', '-rating').strip()

    companies = Company.objects.select_related('industry').prefetch_related('employment_types').all()

    if query:
        companies = companies.filter(
            models.Q(name__icontains=query) |
            models.Q(location__icontains=query) |
            models.Q(industry__name__icontains=query)
        )

    if selected_industry:
        companies = companies.filter(industry__name__iexact=selected_industry)

    if min_rating:
        try:
            val = float(min_rating)
            companies = companies.filter(rating__gte=val)
        except ValueError:
            pass

    if work_setup:
        companies = companies.filter(employment_types__name__icontains=work_setup)

    if has_reviews == '1':
        reviewed_company_ids = Review.objects.values('company_id')
        companies = companies.filter(id__in=Subquery(reviewed_company_ids))

    if has_salaries == '1':
        salary_company_ids = SalaryEntry.objects.values('company_id')
        companies = companies.filter(id__in=Subquery(salary_company_ids))

    sort_mapping = {
        'highest': '-rating',
        'reviews': '-review_count',
        'name': 'name',
        'newest': '-created_at',
    }
    companies = companies.order_by(sort_mapping.get(sort_by, '-rating'), '-review_count')

    industries = Industry.objects.annotate(comp_count=Count('companies')).filter(comp_count__gt=0)

    # Platform statistics
    total_companies = Company.objects.count()
    total_reviews = Review.objects.count()
    total_salaries = SalaryEntry.objects.count()

    # User's followed company IDs for badge status
    followed_ids = set(
        CompanyFollow.objects.filter(user=request.user).values_list('company_id', flat=True)
    )

    context = {
        'companies': companies,
        'query': query,
        'selected_industry': selected_industry,
        'min_rating': min_rating,
        'has_reviews': has_reviews,
        'has_salaries': has_salaries,
        'work_setup': work_setup,
        'sort_by': sort_by,
        'industries': industries,
        'total_companies': total_companies,
        'total_reviews': total_reviews,
        'total_salaries': total_salaries,
        'followed_ids': followed_ids,
    }
    return render(request, 'home/home.html', context)
