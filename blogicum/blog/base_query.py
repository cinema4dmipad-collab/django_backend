from django.db.models import Count, QuerySet
from django.utils import timezone

from .models import Post


def post_base_query(manager=Post.objects,
                    filter=False,
                    annotate=False) -> QuerySet:
    qs = manager.all().select_related('location', 'author', 'category')
    if filter:
        qs = qs.filter(
            is_published=True,
            pub_date__lte=timezone.now(),
            category__is_published=True
        )
    if annotate:
        qs = qs.annotate(comment_count=Count('comments'))
    return qs.order_by('-pub_date')
