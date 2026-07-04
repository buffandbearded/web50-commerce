from django.contrib import admin

from .models import User, Category, Listing, Bid, Comment


class ListingAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "owner", "starting_bid", "category", "active")
    list_filter = ("active", "category")
    search_fields = ("title", "description")


class BidAdmin(admin.ModelAdmin):
    list_display = ("id", "listing", "bidder", "amount", "timestamp")


class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "listing", "commenter", "timestamp")


admin.site.register(User)
admin.site.register(Category)
admin.site.register(Listing, ListingAdmin)
admin.site.register(Bid, BidAdmin)
admin.site.register(Comment, CommentAdmin)