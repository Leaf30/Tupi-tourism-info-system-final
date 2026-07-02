import logging
import os
import secrets
import json

from flask import Flask, render_template, request, redirect, abort

app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or secrets.token_hex(32)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Security headers applied to every response
# ---------------------------------------------------------------------------
@app.after_request
def set_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    return response

# Load destination data
_data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'destinations.json')
try:
    with open(_data_path) as f:
        destinations = json.load(f)
except FileNotFoundError:
    logger.error("destinations.json not found at %s", _data_path)
    destinations = []
except json.JSONDecodeError as e:
    logger.error("Invalid JSON in destinations.json: %s", e)
    destinations = []

# Store reviews in memory for demo purposes
reviews_data = []
review_id_counter = 1  # Counter to create unique IDs for reviews

MAX_USERNAME_LEN = 100
MAX_COMMENT_LEN = 2000

@app.route('/')
def index():
    return render_template('index.html', destinations=destinations)

@app.route('/destination/<int:dest_id>')
def destination(dest_id):
    spot = next((d for d in destinations if d['id'] == dest_id), None)
    if spot is None:
        abort(404)
    spot_reviews = [r for r in reviews_data if r['dest_id'] == dest_id]
    return render_template('destination.html', spot=spot, reviews=spot_reviews)

@app.route('/recommend', methods=['GET', 'POST'])
def recommend():
    category = ''
    filtered = []
    if request.method == 'POST':
        category = request.form.get('category', '').strip().lower()
        filtered = [d for d in destinations if category in d['tags']]
    return render_template('recommend.html', filtered=filtered, category=category)

@app.route('/reviews', methods=['POST'])
def submit_review():
    global review_id_counter

    try:
        dest_id = int(request.form.get('dest_id', ''))
    except (ValueError, TypeError):
        abort(400)

    if not any(d['id'] == dest_id for d in destinations):
        abort(404)

    username = request.form.get('username', '').strip()
    comment = request.form.get('comment', '').strip()

    if not username or not comment:
        abort(400)

    username = username[:MAX_USERNAME_LEN]
    comment = comment[:MAX_COMMENT_LEN]

    try:
        rating = int(request.form.get('rating', ''))
    except (ValueError, TypeError):
        abort(400)

    if rating < 1 or rating > 5:
        abort(400)

    review = {
        'id': review_id_counter,
        'dest_id': dest_id,
        'username': username,
        'comment': comment,
        'rating': rating
    }

    reviews_data.append(review)
    review_id_counter += 1

    return redirect(f'/destination/{dest_id}')

@app.route('/reviews/edit/<int:review_id>', methods=['GET', 'POST'])
def edit_review(review_id):
    review = next((r for r in reviews_data if r['id'] == review_id), None)
    if not review:
        abort(404)

    if request.method == 'POST':
        comment = request.form.get('comment', '').strip()
        if not comment:
            abort(400)
        comment = comment[:MAX_COMMENT_LEN]

        try:
            rating = int(request.form.get('rating', ''))
        except (ValueError, TypeError):
            abort(400)

        if rating < 1 or rating > 5:
            abort(400)

        review['comment'] = comment
        review['rating'] = rating
        return redirect(f'/destination/{review["dest_id"]}')

    return render_template('edit_review.html', review=review)

@app.route('/reviews/delete/<int:review_id>', methods=['POST'])
def delete_review(review_id):
    review = next((r for r in reviews_data if r['id'] == review_id), None)
    if not review:
        abort(404)
    dest_id = review['dest_id']
    reviews_data.remove(review)
    return redirect(f'/destination/{dest_id}')

@app.route('/emergency')
def emergency():
    return render_template('emergency.html')

@app.errorhandler(400)
def bad_request(e):
    return render_template('error.html', code=400,
                           message="Bad request. Please check your input and try again."), 400

@app.errorhandler(404)
def not_found(e):
    return render_template('error.html', code=404,
                           message="The page you're looking for doesn't exist."), 404

@app.errorhandler(500)
def internal_error(e):
    logger.exception("Internal server error")
    return render_template('error.html', code=500,
                           message="Something went wrong on our end. Please try again later."), 500

if __name__ == '__main__':
    app.run(debug=False)
