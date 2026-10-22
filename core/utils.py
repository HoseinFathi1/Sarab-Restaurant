from django.utils.text import slugify


def build_unique_slug(model, value, instance_pk=None):
    base_slug = slugify(value) or "item"
    queryset = model.objects.all()
    if instance_pk is not None:
        queryset = queryset.exclude(pk=instance_pk)
    slug = base_slug
    suffix = 2
    while queryset.filter(slug=slug).exists():
        slug = f"{base_slug}-{suffix}"
        suffix += 1
    return slug
