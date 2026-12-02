from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from home.models import Company


@login_required(login_url='login:login')
def compare_companies_view(request):
    """
    Workplace Comparison Tool:
    Allows Philippine job seekers to evaluate two companies side-by-side
    on compensation, ratings, review volume, and employment terms.
    """
    company_id_1 = request.GET.get('c1')
    company_id_2 = request.GET.get('c2')

    all_companies = Company.objects.all().order_by('name')

    company1 = Company.objects.filter(pk=company_id_1).first() if company_id_1 else None
    company2 = Company.objects.filter(pk=company_id_2).first() if company_id_2 else None

    # Fallback default pair if none selected
    if not company1 and all_companies.exists():
        company1 = all_companies[0]
    if not company2 and all_companies.count() > 1:
        company2 = all_companies[1]

    data1 = company1.salary_summary() if company1 else None
    data2 = company2.salary_summary() if company2 else None

    context = {
        'all_companies': all_companies,
        'company1': company1,
        'company2': company2,
        'data1': data1,
        'data2': data2,
    }
    return render(request, 'compare/compare.html', context)
