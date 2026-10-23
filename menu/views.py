from django.db.models import Q
from django.views.generic import DetailView, ListView

from .models import Category, MenuItem

SORT_CHOICES = [
    ("", "Recommended"),
    ("name", "Name"),
    ("price_low", "Price: low to high"),
    ("price_high", "Price: high to low"),
]

SORT_ORDERINGS = {
    "name": ["name"],
    "price_low": ["price", "name"],
    "price_high": ["-price", "name"],
}


class MenuItemListView(ListView):
    model = MenuItem
    template_name = "menu/menu_list.html"
    context_object_name = "items"
    paginate_by = 9

    def get_queryset(self):
        queryset = MenuItem.objects.select_related("category").filter(is_available=True)

        category_slug = self.request.GET.get("category", "")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        search = self.request.GET.get("q", "").strip()
        if search:
            queryset = queryset.filter(Q(name__icontains=search) | Q(description__icontains=search))

        ordering = SORT_ORDERINGS.get(self.request.GET.get("sort", ""))
        if ordering:
            queryset = queryset.order_by(*ordering)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query_params = self.request.GET.copy()
        query_params.pop("page", None)
        context.update(
            {
                "categories": Category.objects.all(),
                "selected_category": self.request.GET.get("category", ""),
                "search": self.request.GET.get("q", "").strip(),
                "sort": self.request.GET.get("sort", ""),
                "sort_choices": SORT_CHOICES,
                "query_string": query_params.urlencode(),
            }
        )
        return context


class MenuItemDetailView(DetailView):
    model = MenuItem
    template_name = "menu/menu_detail.html"
    context_object_name = "item"

    def get_queryset(self):
        return MenuItem.objects.select_related("category").filter(is_available=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["related_items"] = (
            MenuItem.objects.select_related("category")
            .filter(category=self.object.category, is_available=True)
            .exclude(pk=self.object.pk)[:3]
        )
        return context
