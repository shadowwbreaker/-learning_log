from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import BlogPostForm
from .models import BlogPost


def home(request):
    return render(request, 'blogs/home.html', {'posts': BlogPost.objects.select_related('owner')})


@login_required
@require_http_methods(['GET', 'POST'])
def post_form(request, post_id=None):
    post = get_object_or_404(BlogPost, pk=post_id, owner=request.user) if post_id is not None else None
    form = BlogPostForm(request.POST if request.method == 'POST' else None, instance=post)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.owner = request.user
        post.save()
        return redirect('blogs:home')
    return render(request, 'blogs/form.html', {'form': form, 'editing': post_id is not None})
