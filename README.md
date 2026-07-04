# Commerce

## About

This project is an eBay-like e-commerce auction site built with Django. Users can post auction listings, place bids on listings, comment on those listings, and add listings to a personal watchlist.

This was built as Project 2 for Harvard's CS50W (Web Programming with Python and JavaScript).

## Features

- **Create Listing**: Signed-in users can create a new listing with a title, description, and starting bid, plus an optional image URL and category.
- **Active Listings Page**: The default route displays every listing that's still active, showing its title, current price, photo, and category.
- **Listing Page**: Displays all details of a listing, including its current price.
  - Signed-in users can add or remove the listing from their watchlist.
  - Signed-in users can place a bid, which must be at least as large as the starting bid and greater than any existing bids. Invalid bids show an error message instead of being accepted.
  - The user who created the listing can close the auction, at which point the highest bidder is declared the winner.
  - If the auction is closed and the visiting user is the winner, the page indicates that they won.
  - Signed-in users can add comments, and all comments are displayed on the page.
- **Watchlist Page**: Shows every listing a signed-in user has added to their watchlist.
- **Categories Page**: Lists every category. Clicking one shows all active listings currently filed under it.
- **Django Admin**: All models (listings, bids, comments, categories) are registered in the admin interface, where staff can view, add, edit, or delete entries — this is also how categories get created, since regular users don't have that option on the site itself.

## File Structure

- `auctions/models.py`: defines `User` (extended with a watchlist), `Category`, `Listing`, `Bid`, and `Comment`
- `auctions/forms.py`: `ModelForm`s for creating listings, placing bids, and posting comments
- `auctions/views.py`: all view functions handling listings, bidding, watchlist, comments, and categories
- `auctions/urls.py`: maps each URL route to its view function
- `auctions/admin.py`: registers all models with the Django admin site
- `auctions/templates/auctions/`: all HTML templates, extending a shared `layout.html`
- `auctions/static/auctions/styles.css`: styling on top of Bootstrap

## How to Run

1. Create and activate a virtual environment:
python3 -m venv venv
source venv/bin/activate

2. Install dependencies:
pip install django

3. Make and apply migrations:
python manage.py makemigrations auctions
python manage.py migrate

4. Create a superuser so you can log into the admin site and add categories:
python manage.py createsuperuser

5. Run the development server:
python manage.py runserver

6. Visit `http://127.0.0.1:8000/` in your browser, and `http://127.0.0.1:8000/admin/` to manage categories and other data.