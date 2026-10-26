from django import forms

from core.forms import StyledFormMixin

from .cart import MAX_QUANTITY_PER_ITEM
from .models import Order


class CartAddForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, max_value=MAX_QUANTITY_PER_ITEM, initial=1)


class CartQuantityForm(forms.Form):
    quantity = forms.IntegerField(min_value=0, max_value=MAX_QUANTITY_PER_ITEM)


class CheckoutForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ("customer_name", "phone_number", "notes")
        labels = {"customer_name": "Name", "phone_number": "Phone number"}
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Allergies, pickup time, etc."}),
        }
