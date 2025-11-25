from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy


from .post_utils import user_is_owner, pagination_page
from .base_query import post_base_query
from .models import Post, Category, Comment
from .forms import PostForm, CommentForm, UserForm


def index(request):
    posts = post_base_query(filter=True, annotate=True)
    page_obj = pagination_page(request, posts)
    context = {
        'page_obj': page_obj
    }
    return render(request, 'blog/index.html', context)


def post_detail(request, post_id):
    current = get_object_or_404(Post, id=post_id)
    if request.user != current.author:
        current = get_object_or_404(post_base_query(filter=True), id=post_id)
    form = CommentForm(request.POST or None)
    comments = (
        current.comments.all().order_by('created_at').select_related('author')
    )
    context = {
        'form': form,
        'post': current,
        'comments': comments,
    }
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True
    )
    posts = post_base_query(manager=category.posts, filter=True, annotate=True)
    page_obj = pagination_page(request, posts)
    context = {
        'post_list': posts,
        'page_obj': page_obj,
        'category': category
    }
    return render(request, 'blog/category.html', context)


def user_profile(request, username):
    user = get_object_or_404(User, username=username)
    posts = post_base_query(
        manager=user.posts,
        filter=(True if request.user != user else False),
        annotate=True
    )
    page_obj = pagination_page(request, posts)
    context = {
        'profile': user,
        'page_obj': page_obj
    }
    return render(request, 'blog/profile.html', context)


@login_required(login_url=reverse_lazy("login"))
def post_create(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)
    context = {
        'form': form,
    }
    return render(request, 'blog/create.html', context)


@login_required(login_url=reverse_lazy("login"))
def edit_profile(request):
    form = UserForm(request.POST or None, instance=request.user)
    context = {
        'form': form,
    }
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/user.html', context)


@user_is_owner
def delete_comment(request, post_id, comment_id):
    instance = get_object_or_404(Comment, id=comment_id, post_id=post_id)
    if request.method == 'POST':
        instance.delete()
        return redirect('blog:post_detail', post_id=post_id)
    context = {
        'comment': instance,
    }
    return render(request, 'blog/comment.html', context)


@user_is_owner
def edit_comment(request, post_id, comment_id):
    instance = get_object_or_404(Comment, id=comment_id, post_id=post_id)
    form = CommentForm(request.POST or None, request.FILES or None,
                       instance=instance)
    context = {
        'form': form,
        'comment': instance,
    }
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', context)


@user_is_owner
def edit_post(request, post_id):
    instance = get_object_or_404(post_base_query(), id=post_id)
    form = PostForm(request.POST or None, request.FILES or None,
                    instance=instance)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    context = {'post': instance, 'form': form}
    return render(request, 'blog/create.html', context)


@user_is_owner
def delete_post(request, post_id):
    instance = get_object_or_404(post_base_query(), id=post_id)
    context = {'post': instance}
    if request.method == 'POST':
        instance.delete()
        return redirect('blog:index')
    return render(request, 'blog/create.html', context)


@login_required(login_url=reverse_lazy("login"))
def add_comment(request, post_id):
    form = CommentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = get_object_or_404(post_base_query(), id=post_id)
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)
    return redirect('blog:post_detail', post_id=post_id)
