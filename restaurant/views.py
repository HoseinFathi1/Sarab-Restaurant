from django.views.generic import TemplateView

from menu.models import MenuItem


class HomeView(TemplateView):
    template_name = "restaurant/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["featured_items"] = (
            MenuItem.objects.select_related("category")
            .filter(is_available=True, is_featured=True)[:6]
        )
        return context
