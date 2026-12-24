from django import forms


class EquipmentForm(forms.Form):
    code = forms.CharField(label="Інвентарний номер", max_length=24,
                           widget=forms.TextInput(attrs={"placeholder": "INV-001"}))
    name = forms.CharField(label="Назва обладнання", max_length=80,
                           widget=forms.TextInput(attrs={"placeholder": "Монітор"}))
    room = forms.CharField(label="Кабінет", max_length=20,
                           widget=forms.TextInput(attrs={"placeholder": "204"}))

    def clean_code(self):
        code = self.cleaned_data["code"].upper()
        if len(code) > 24 or not all(c.isalnum() or c == "-" for c in code) or not any(c.isalnum() for c in code):
            raise forms.ValidationError("Вкажіть номер з літер або цифр. Допускається дефіс.")
        return code
