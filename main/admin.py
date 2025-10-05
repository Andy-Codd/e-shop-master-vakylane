from django.contrib import admin
from .models import Client

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'email', 'phone', 'address')
    search_fields = ('utilisateur__email', 'utilisateur__first_name', 'utilisateur__last_name', 'phone')
    list_filter = ('utilisateur__is_active',)

    def email(self, obj):
        return obj.utilisateur.email
    email.short_description = 'Email'
