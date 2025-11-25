from django.shortcuts import get_object_or_404, redirect
from django.core.paginator import Paginator
from django.conf import settings

from .models import Post, Comment


def user_is_owner(func):
    """
    Данный декоратор проверяет, является ли пользователь владельцем
    либо поста, либо комментария, а также проверяет права администратора.
    """
    def wrapper(request, *args, **kwargs):
        is_admin = request.user.is_superuser
        post_id = kwargs.get('post_id')
        comment_id = kwargs.get('comment_id')
        if comment_id:
            comment_obj = get_object_or_404(Comment, pk=comment_id)
            if not (comment_obj.author == request.user or is_admin):
                return redirect('blog:post_detail', post_id=post_id)
        elif post_id:
            post_obj = get_object_or_404(Post, pk=post_id)
            if not (post_obj.author == request.user or is_admin):
                return redirect('blog:post_detail', post_id=post_id)
        return func(request, *args, **kwargs)
    return wrapper


def pagination_page(request, queryset):
    paginator = Paginator(queryset, settings.POSTS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return page_obj
