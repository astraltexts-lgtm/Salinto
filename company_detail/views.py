from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from home.models import (
    Company,
    CompanyFollow,
    ModerationFlag,
    Review,
    ReviewVote,
)
from .forms import ModerationFlagForm, ReviewForm, SalaryEntryForm


@login_required(login_url='login:login')
def company_detail_view(request, pk):
    """
    Company Detail screen: displays full company profile, ratings distribution,
    reviews, salary benchmarks, 13th-month estimates, and submission forms.
    """
    company = get_object_or_404(
        Company.objects.select_related('industry').prefetch_related('employment_types'),
        pk=pk
    )

    is_following = CompanyFollow.objects.filter(user=request.user, company=company).exists()
    followers_count = company.followers.count()

    rating_distribution = company.rating_distribution()
    recommendation_pct = company.recommendation_percentage()
    salary_summary = company.salary_summary()

    reviews_qs = company.reviews.select_related('user', 'user__profile', 'employment_type').all()

    review_sort = request.GET.get('review_sort', 'newest')
    rating_filter = request.GET.get('star', '')

    if rating_filter and rating_filter.isdigit():
        reviews_qs = reviews_qs.filter(rating=int(rating_filter))

    if review_sort == 'highest':
        reviews_qs = reviews_qs.order_by('-rating', '-created_at')
    elif review_sort == 'lowest':
        reviews_qs = reviews_qs.order_by('rating', '-created_at')
    else:
        reviews_qs = reviews_qs.order_by('-created_at')

    reviews = list(reviews_qs)
    user_votes = {
        v.review_id: v.is_helpful
        for v in ReviewVote.objects.filter(user=request.user, review__in=reviews)
    }

    salaries = company.salary_entries.select_related('employment_type', 'submitted_by').all()
    roles_summary = (
        company.salary_entries
        .values('job_title')
        .annotate(avg_salary=Avg('monthly_salary'), count=Count('id'))
        .order_by('-avg_salary')
    )

    active_tab = request.GET.get('tab', 'reviews')

    context = {
        'company': company,
        'is_following': is_following,
        'followers_count': followers_count,
        'rating_distribution': rating_distribution,
        'recommendation_pct': recommendation_pct,
        'salary_summary': salary_summary,
        'reviews': reviews,
        'user_votes': user_votes,
        'review_sort': review_sort,
        'rating_filter': rating_filter,
        'salaries': salaries,
        'roles_summary': roles_summary,
        'active_tab': active_tab,
        'review_form': ReviewForm(),
        'salary_form': SalaryEntryForm(),
        'flag_form': ModerationFlagForm(),
    }
    return render(request, 'company_detail/company_detail.html', context)


@login_required(login_url='login:login')
@require_POST
def toggle_follow_view(request, pk):
    """Toggles following status for the given company with AJAX & POST support."""
    company = get_object_or_404(Company, pk=pk)
    follow_obj = CompanyFollow.objects.filter(user=request.user, company=company).first()

    if follow_obj:
        follow_obj.delete()
        is_following = False
        msg = f'You unfollowed {company.name}.'
    else:
        CompanyFollow.objects.create(user=request.user, company=company)
        is_following = True
        msg = f'You are now following {company.name}!'

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'ok',
            'is_following': is_following,
            'followers_count': company.followers.count(),
            'message': msg,
        })

    if is_following:
        messages.success(request, msg)
    else:
        messages.info(request, msg)

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER')
    return redirect(next_url or 'company_detail:company_detail', pk=pk)


@login_required(login_url='login:login')
@require_POST
def add_review_view(request, pk):
    """Submits a new review for the company."""
    company = get_object_or_404(Company, pk=pk)
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.user = request.user
        review.company = company
        review.save()
        messages.success(request, 'Salamat! Your workplace review has been published.')
    else:
        messages.error(request, 'Could not post review. Please check the fields and try again.')

    return redirect(f"{redirect('company_detail:company_detail', pk=pk).url}?tab=reviews")


@login_required(login_url='login:login')
@require_POST
def add_salary_view(request, pk):
    """Submits a new salary report for a role at the company."""
    company = get_object_or_404(Company, pk=pk)
    form = SalaryEntryForm(request.POST)
    if form.is_valid():
        salary = form.save(commit=False)
        salary.company = company
        if not form.cleaned_data.get('is_anonymous'):
            salary.submitted_by = request.user
        else:
            salary.submitted_by = None
        salary.save()
        messages.success(request, 'Salary insight recorded! Thank you for promoting workplace transparency.')
    else:
        messages.error(request, 'Could not submit salary. Please ensure salary amount is valid.')

    return redirect(f"{redirect('company_detail:company_detail', pk=pk).url}?tab=salaries")


@login_required(login_url='login:login')
@require_POST
def vote_review_view(request, pk):
    """Records helpful/unhelpful votes with AJAX & standard POST support."""
    review = get_object_or_404(Review, pk=pk)
    is_helpful = request.POST.get('is_helpful', 'true').lower() in ('true', '1')

    vote = ReviewVote.objects.filter(user=request.user, review=review).first()
    user_state = None
    if vote:
        if vote.is_helpful == is_helpful:
            vote.delete()
            user_state = None
        else:
            vote.is_helpful = is_helpful
            vote.save()
            user_state = is_helpful
    else:
        ReviewVote.objects.create(user=request.user, review=review, is_helpful=is_helpful)
        user_state = is_helpful

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'ok',
            'helpful_count': review.helpful_count(),
            'unhelpful_count': review.unhelpful_count(),
            'user_vote': user_state,
        })

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER')
    return redirect(next_url or 'company_detail:company_detail', pk=review.company_id)


@login_required(login_url='login:login')
@require_POST
def flag_review_view(request, pk):
    """Flags a review for community moderation."""
    review = get_object_or_404(Review, pk=pk)
    form = ModerationFlagForm(request.POST)
    if form.is_valid():
        flag = form.save(commit=False)
        flag.review = review
        flag.reported_by = request.user
        flag.status = ModerationFlag.STATUS_PENDING
        flag.save()
        messages.info(request, 'Review submitted to moderation queue. Thank you for keeping Salinto authentic.')
    else:
        messages.error(request, 'Could not submit report. Please specify a reason.')

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER')
    return redirect(next_url or 'company_detail:company_detail', pk=review.company_id)
