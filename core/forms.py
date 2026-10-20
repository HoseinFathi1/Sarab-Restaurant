from django import forms


class StyledFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css_class = self.css_class_for(field.widget)
            existing = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = f"{existing} {css_class}".strip()

    @staticmethod
    def css_class_for(widget):
        if isinstance(widget, forms.CheckboxInput):
            return "form-check-input"
        if isinstance(widget, forms.Select):
            return "form-select"
        return "form-control"
