from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse

from .forms import NewListingForm, BidForm, CommentForm
from .models import User, Category, Listing, Bid, Comment


def index(request):
    """Default route: show every listing that's still active."""
    listings = Listing.objects.filter(active=True).order_by("-created_at")
    return render(request, "auctions/index.html", {"listings": listings})


def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")


@login_required
def create_listing(request):
    if request.method == "POST":
        form = NewListingForm(request.POST)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = request.user
            listing.save()
            return HttpResponseRedirect(reverse("listing", args=[listing.id]))
    else:
        form = NewListingForm()

    return render(request, "auctions/create_listing.html", {"form": form})


def listing_page(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    user = request.user

    on_watchlist = (
        user.is_authenticated and listing.watchers.filter(pk=user.pk).exists()
    )
    is_owner = user.is_authenticated and listing.owner == user
    won = (
        user.is_authenticated
        and not listing.active
        and listing.winner == user
    )

    context = {
        "listing": listing,
        "on_watchlist": on_watchlist,
        "is_owner": is_owner,
        "won": won,
        "bid_form": BidForm(),
        "comment_form": CommentForm(),
        "comments": listing.comments.all(),
        "bid_count": listing.bids.count(),
    }
    return render(request, "auctions/listing.html", context)


@login_required
def toggle_watchlist(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    user = request.user

    if listing.watchers.filter(pk=user.pk).exists():
        user.watchlist.remove(listing)
    else:
        user.watchlist.add(listing)

    return HttpResponseRedirect(reverse("listing", args=[listing.id]))


@login_required
def place_bid(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)

    if request.method == "POST":
        form = BidForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data["amount"]
            current = listing.current_price()

            # A bid has to clear the starting bid, and beat any existing bid.
            valid = amount >= listing.starting_bid and (
                listing.bids.count() == 0 or amount > current
            )

            if valid:
                bid = form.save(commit=False)
                bid.listing = listing
                bid.bidder = request.user
                bid.save()
                messages.success(request, "Your bid was placed successfully.")
            else:
                messages.error(
                    request,
                    f"Your bid must be at least ${listing.starting_bid} and "
                    f"greater than the current price of ${current}.",
                )

    return HttpResponseRedirect(reverse("listing", args=[listing.id]))


@login_required
def close_auction(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)

    # Only the person who created the listing can close it.
    if request.method == "POST" and listing.owner == request.user:
        top_bid = listing.highest_bid()
        listing.active = False
        if top_bid:
            listing.winner = top_bid.bidder
        listing.save()

    return HttpResponseRedirect(reverse("listing", args=[listing.id]))


@login_required
def add_comment(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.listing = listing
            comment.commenter = request.user
            comment.save()

    return HttpResponseRedirect(reverse("listing", args=[listing.id]))


@login_required
def watchlist(request):
    listings = request.user.watchlist.all()
    return render(request, "auctions/watchlist.html", {"listings": listings})


def categories(request):
    all_categories = Category.objects.order_by("name")
    return render(request, "auctions/categories.html", {"categories": all_categories})


def category_page(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    listings = category.listings.filter(active=True).order_by("-created_at")
    return render(request, "auctions/category.html", {
        "category": category,
        "listings": listings,
    })