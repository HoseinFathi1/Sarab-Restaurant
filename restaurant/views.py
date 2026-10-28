from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponse
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, TemplateView

from menu.models import MenuItem

from .forms import ContactForm
from .models import ContactMessage


class HomeView(TemplateView):
    template_name = "restaurant/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["featured_items"] = (
            MenuItem.objects.select_related("category")
            .filter(is_available=True, is_featured=True)[:6]
        )
        return context


class ContactView(SuccessMessageMixin, CreateView):
    model = ContactMessage
    form_class = ContactForm
    template_name = "restaurant/contact.html"
    success_url = reverse_lazy("restaurant:contact")
    success_message = "Thank you! Your message has been sent."

    def get_initial(self):
        initial = super().get_initial()
        user = self.request.user
        if user.is_authenticated:
            initial.update({"name": user.get_full_name() or user.username, "email": user.email})
        return initial


def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /accounts/",
        "Disallow: /orders/",
        "Disallow: /reservations/",
        f"Sitemap: {request.build_absolute_uri(reverse('sitemap'))}",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")
