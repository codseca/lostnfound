# from django.db import models

# class Item(models.Model):
#     STATUS_CHOICES = [
#         ('Lost', 'Lost'),
#         ('Found', 'Found'),
#     ]
#     name = models.CharField(max_length=100)
#     description = models.TextField()
#     photo = models.ImageField(upload_to='items/')
#     contact = models.CharField(max_length=50)
#     status = models.CharField(max_length=10, choices=STATUS_CHOICES)
#     verified = models.BooleanField(default=False)

#     def __str__(self):
#         return f"{self.name} ({self.status})"
# from django.db import models
# from django.contrib.auth.models import User

# class Item(models.Model):
#     CATEGORY_CHOICES = [
#         ('lost', 'Lost'),
#         ('found', 'Found'),
#     ]

#     name = models.CharField(max_length=100)
#     description = models.TextField()
#     category = models.CharField(max_length=10, choices=CATEGORY_CHOICES, default='lost')
#     status = models.CharField(max_length=10, choices=[('open', 'Open'), ('closed', 'Closed')], default='open')
#     photo = models.ImageField(upload_to='items/', blank=True, null=True)
#     user = models.ForeignKey(User, on_delete=models.CASCADE)

#     def __str__(self):
#         return self.name
from django.db import models
from django.contrib.auth.models import User

class Item(models.Model):
    ITEM_STATUS_CHOICES = [
        ('lost', 'Lost'),
        ('found', 'Found'),
    ]
    ADMIN_STATUS_CHOICES = [
        ('pending', 'Pending Verification'),
        ('verified', 'Verified by Admin'),
        ('claimed', 'Item Claimed'),
        ('closed', 'Case Closed'),
    ]
    CATEGORY_CHOICES = [
        ('electronics', 'Electronics'),
        ('clothing', 'Clothing & Accessories'),
        ('books', 'Books & Study Materials'),
        ('jewelry', 'Jewelry'),
        ('keys', 'Keys & ID Cards'),
        ('bags', 'Bags & Backpacks'),
        ('sports', 'Sports Equipment'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=100, help_text="What is this item? (e.g., iPhone 12, Black Backpack)")
    description = models.TextField(help_text="Detailed description including color, brand, identifying features")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    status = models.CharField(max_length=20, choices=ITEM_STATUS_CHOICES)
    admin_status = models.CharField(max_length=20, choices=ADMIN_STATUS_CHOICES, default='pending')
    photo = models.ImageField(upload_to='items/', blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Contact and location info
    contact_email = models.EmailField(blank=True, null=True)
    contact_phone = models.CharField(max_length=15, blank=True, null=True)
    location_found = models.CharField(max_length=200, blank=True, null=True, help_text="Where was it found? (e.g., Library, Cafeteria)")
    location_lost = models.CharField(max_length=200, blank=True, null=True, help_text="Where did you lose it?")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    claimed_at = models.DateTimeField(null=True, blank=True)
    claimed_by = models.ForeignKey(User, related_name='claimed_items', on_delete=models.SET_NULL, null=True, blank=True)
    
    # Additional info
    estimated_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Estimated value (optional)")
    unique_features = models.TextField(blank=True, null=True, help_text="Any unique features, scratches, stickers, etc.")

    def __str__(self):
        return f"{self.name} ({self.status})"
    
    def get_matching_items(self):
        """Find potential matches for this item"""
        if self.status == 'lost':
            # If this is a lost item, find found items that might match
            return Item.objects.filter(
                status='found',
                admin_status='verified',
                category=self.category
            ).exclude(id=self.id)
        else:
            # If this is a found item, find lost items that might match
            return Item.objects.filter(
                status='lost',
                admin_status='verified',
                category=self.category
            ).exclude(id=self.id)
    
    def can_be_claimed_by(self, user):
        """Check if a user can claim this item"""
        if self.admin_status != 'verified':
            return False, "Item is not verified yet"
        if self.status == 'lost':
            return False, "You cannot claim a lost item"
        if self.claimed_by:
            return False, "Item has already been claimed"
        return True, "Item can be claimed"
    
    def get_contact_info(self, requesting_user):
        """Get contact information if user is authorized"""
        if requesting_user == self.user or requesting_user.is_superuser:
            return {
                'email': self.contact_email,
                'phone': self.contact_phone,
                'full_access': True
            }
        elif self.admin_status == 'verified':
            return {
                'email': self.contact_email,
                'phone': self.contact_phone,
                'full_access': False
            }
        return None
