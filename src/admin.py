from django.contrib import admin

from .models import Channel, Message, Organization, Profile


class ChannelInline(admin.TabularInline):
    model = Channel
    extra = 0
    fields = ("name", "description", "created_at")
    readonly_fields = ("created_at",)


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "channel_count", "created_at")
    search_fields = ("name", "description")
    readonly_fields = ("created_at",)
    inlines = [ChannelInline]

    @admin.display(description="Channels")
    def channel_count(self, obj):
        return obj.channels.count()


@admin.register(Channel)
class ChannelAdmin(admin.ModelAdmin):
    list_display = ("name", "organization", "created_at")
    list_select_related = ("organization",)
    list_filter = ("organization",)
    search_fields = ("name", "description", "organization__name")
    readonly_fields = ("created_at",)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "display_name", "created_at")
    search_fields = ("user__username", "display_name", "bio")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("short_content", "author", "channel", "created_at")
    list_select_related = ("author", "channel__organization")
    list_filter = ("channel__organization", "channel", "created_at")
    search_fields = ("content", "author__username", "channel__name")
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"

    @admin.display(description="Content")
    def short_content(self, obj):
        return obj.content[:50]
