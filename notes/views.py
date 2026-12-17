from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from .models import StudySet
from .nlp import analyze


def mine(request):
    if not request.session.session_key:
        request.session.create()
    return StudySet.objects.filter(owner=request.session.session_key)


@require_http_methods(['GET', 'POST'])
def home(request):
    sets = mine(request)
    error = ''
    if request.method == 'POST':
        source = request.POST.get('source', '').strip()
        try:
            if not 40 <= len(source) <= 20000:
                raise ValueError('Enter 40 to 20,000 characters.')
            length = int(request.POST.get('length', '3'))
            if length not in (1, 3, 5):
                raise ValueError('Select 1, 3 or 5 sentences.')
            result = analyze(source, length)
        except ValueError as exc:
            error = str(exc)
        else:
            item = sets.create(owner=request.session.session_key,
                title=request.POST.get('title', '').strip()[:100] or source[:48],
                source=source, result=result)
            return redirect('review', pk=item.pk)
    return render(request, 'home.html', {'recent': sets.order_by('-pk')[:10], 'error': error})


@require_http_methods(['GET', 'POST'])
def review(request, pk):
    item = get_object_or_404(mine(request), pk=pk)
    questions = item.result['questions']
    score = None
    if request.method == 'POST':
        if 'delete' in request.POST:
            item.delete()
            return redirect('home')
        score = 0
        for i, q in enumerate(questions):
            q['selected'] = request.POST.get(str(i))
            score += q['selected'] == q['answer']
        item.best = max(item.best or 0, score)
        item.save(update_fields=['best'])
    return render(request, 'review.html', {'item': item, 'questions': questions, 'score': score})
