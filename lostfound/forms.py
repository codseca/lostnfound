from django import forms
from .models import Item

class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = [
            'name', 'description', 'category', 'status', 'photo',
            'contact_email', 'contact_phone', 'location_found', 'location_lost',
            'estimated_value', 'unique_features'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe the item in detail...'}),
            'unique_features': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Any unique features, scratches, stickers, etc.'}),
            'contact_email': forms.EmailInput(attrs={'placeholder': 'your.email@college.edu'}),
            'contact_phone': forms.TextInput(attrs={'placeholder': '+1 (555) 123-4567'}),
            'location_found': forms.TextInput(attrs={'placeholder': 'e.g., Library, Cafeteria, Parking Lot'}),
            'location_lost': forms.TextInput(attrs={'placeholder': 'e.g., Library, Cafeteria, Parking Lot'}),
            'estimated_value': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
        }
        help_texts = {
            'name': 'What is this item? Be specific (e.g., "iPhone 12 Pro Max, Black")',
            'description': 'Include color, brand, size, and any identifying features',
            'photo': 'Upload a clear photo of the item (recommended)',
        }
# class ItemForm(forms.ModelForm):
#     class Meta:
#         model = Item
#         fields = ['name', 'description', 'status', 'photo']   # removed category
