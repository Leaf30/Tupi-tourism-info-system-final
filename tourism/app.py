from flask import Flask, render_template, request, redirect
import json
import os

app = Flask(__name__)

# Load destination data
_data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'destinations.json')
with open(_data_path) as f:
    destinations = json.load(f)

# Store reviews in memory for demo purposes
reviews_data = []
review_id_counter = 1  # Counter to create unique IDs for reviews

@app.route('/')
def index():
    return render_template('index.html', destinations=destinations)

@app.route('/destination/<int:dest_id>')
def destination(dest_id):
    spot = next((d for d in destinations if d['id'] == dest_id), None)
    spot_reviews = [r for r in reviews_data if r['dest_id'] == dest_id]
    return render_template('destination.html', spot=spot, reviews=spot_reviews)

@app.route('/recommend', methods=['GET', 'POST'])
def recommend():
    category = ''
    filtered = []
    if request.method == 'POST':
        category = request.form.get('category', '').lower()
        filtered = [d for d in destinations if category in d['tags']]
    return render_template('recommend.html', filtered=filtered, category=category)

@app.route('/reviews', methods=['POST'])
def submit_review():
    global review_id_counter
    dest_id = int(request.form['dest_id'])
    username = request.form['username']
    comment = request.form['comment']
    rating = int(request.form['rating'])
    
    # Add a unique ID to the review
    review = {
        'id': review_id_counter,
        'dest_id': dest_id,
        'username': username,
        'comment': comment,
        'rating': rating
    }
    
    reviews_data.append(review)
    review_id_counter += 1  # Increment the counter for the next review
    
    return redirect(f'/destination/{dest_id}')

@app.route('/reviews/edit/<int:review_id>', methods=['GET', 'POST'])
def edit_review(review_id):
    review = next((r for r in reviews_data if r['id'] == review_id), None)
    if not review:
        return redirect('/')
    
    if request.method == 'POST':
        review['comment'] = request.form['comment']
        review['rating'] = int(request.form['rating'])
        return redirect(f'/destination/{review["dest_id"]}')
    
    return render_template('edit_review.html', review=review)

@app.route('/reviews/delete/<int:review_id>', methods=['POST'])
def delete_review(review_id):
    review = next((r for r in reviews_data if r['id'] == review_id), None)
    if review:
        reviews_data.remove(review)
    return redirect(f'/destination/{review["dest_id"]}')

@app.route('/emergency')
def emergency():
    return render_template('emergency.html')

if __name__ == '__main__':
    app.run(debug=True)
