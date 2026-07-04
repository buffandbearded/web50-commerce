from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    # Every user gets a watchlist of listings they want to keep an eye on.
    # It's a many-to-many because a listing can be watched by many users,
    # and a user can watch many listings.
    watchlist = models.ManyToManyField(
        "Listing", blank=True, related_name="watchers"
    )


class Category(models.Model):
    # Just a simple label, e.g. "Fashion", "Toys", "Electronics".
    name = models.CharField(max_length=64, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Categories"


class Listing(models.Model):
    title = models.CharField(max_length=128)
    description = models.TextField()
    starting_bid = models.DecimalField(max_digits=10, decimal_places=2)

    # Both of these are optional per the spec.
    image_url = models.URLField(blank=True, null=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="listings",
    )

    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="listings"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    # Flips to False once the owner closes the auction.
    active = models.BooleanField(default=True)

    # Filled in once the auction is closed and a highest bidder exists.
    winner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="won_listings",
    )

    def current_price(self):
        """Highest bid placed so far, or the starting bid if there are no bids yet."""
        top_bid = self.bids.order_by("-amount").first()
        return top_bid.amount if top_bid else self.starting_bid

    def highest_bid(self):
        """Returns the Bid object itself (not just the amount), or None."""
        return self.bids.order_by("-amount").first()

    def __str__(self):
        return f"{self.title} (listing #{self.id})"


class Bid(models.Model):
    listing = models.ForeignKey(
        Listing, on_delete=models.CASCADE, related_name="bids"
    )
    bidder = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="bids"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"${self.amount} on '{self.listing.title}' by {self.bidder.username}"


class Comment(models.Model):
    listing = models.ForeignKey(
        Listing, on_delete=models.CASCADE, related_name="comments"
    )
    commenter = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="comments"
    )
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.commenter.username} on '{self.listing.title}'"

    class Meta:
        ordering = ["-timestamp"]