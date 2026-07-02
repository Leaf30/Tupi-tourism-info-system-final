import json
import pytest
import app as app_module


# ---------------------------------------------------------------------------
# Destination data loading
# ---------------------------------------------------------------------------
class TestDestinationData:
    def test_destinations_loaded(self):
        assert len(app_module.destinations) > 0

    def test_destination_has_required_keys(self):
        required = {'id', 'name', 'description', 'latitude', 'longitude', 'tags', 'media'}
        for dest in app_module.destinations:
            assert required.issubset(dest.keys()), f"Missing keys in {dest.get('name')}"

    def test_destination_ids_are_unique(self):
        ids = [d['id'] for d in app_module.destinations]
        assert len(ids) == len(set(ids))

    def test_destination_tags_are_lists(self):
        for dest in app_module.destinations:
            assert isinstance(dest['tags'], list)


# ---------------------------------------------------------------------------
# Index route
# ---------------------------------------------------------------------------
class TestIndexRoute:
    def test_index_returns_200(self, client):
        resp = client.get('/')
        assert resp.status_code == 200

    def test_index_contains_destination_names(self, client):
        resp = client.get('/')
        html = resp.data.decode()
        for dest in app_module.destinations:
            assert dest['name'] in html


# ---------------------------------------------------------------------------
# Destination detail route
# ---------------------------------------------------------------------------
class TestDestinationRoute:
    def test_valid_destination(self, client):
        resp = client.get('/destination/1')
        assert resp.status_code == 200
        assert b'Mt. Matutum' in resp.data

    def test_all_destinations_accessible(self, client):
        for dest in app_module.destinations:
            resp = client.get(f'/destination/{dest["id"]}')
            assert resp.status_code == 200

    def test_destination_shows_description(self, client):
        resp = client.get('/destination/2')
        assert b'tarsier' in resp.data.lower()

    def test_destination_with_no_reviews(self, client):
        resp = client.get('/destination/1')
        assert resp.status_code == 200

    def test_nonexistent_destination_returns_404(self, client):
        resp = client.get('/destination/9999')
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Recommend route
# ---------------------------------------------------------------------------
class TestRecommendRoute:
    def test_recommend_get(self, client):
        resp = client.get('/recommend')
        assert resp.status_code == 200

    def test_recommend_post_with_matching_category(self, client):
        resp = client.post('/recommend', data={'category': 'hiking'})
        assert resp.status_code == 200
        html = resp.data.decode()
        assert 'Mt. Matutum' in html

    def test_recommend_post_with_no_match(self, client):
        resp = client.post('/recommend', data={'category': 'scuba'})
        assert resp.status_code == 200

    def test_recommend_post_resort_category(self, client):
        resp = client.post('/recommend', data={'category': 'resort'})
        html = resp.data.decode()
        assert 'SHELLROCK' in html or 'RIVER RANCH' in html

    def test_recommend_post_empty_category(self, client):
        resp = client.post('/recommend', data={'category': ''})
        assert resp.status_code == 200

    def test_recommend_case_insensitive_input(self, client):
        resp = client.post('/recommend', data={'category': 'Hiking'})
        assert resp.status_code == 200
        html = resp.data.decode()
        assert 'Mt. Matutum' in html


# ---------------------------------------------------------------------------
# Submit review
# ---------------------------------------------------------------------------
class TestSubmitReview:
    def test_submit_review_redirects(self, client):
        resp = client.post('/reviews', data={
            'dest_id': '1',
            'username': 'alice',
            'comment': 'Great place!',
            'rating': '5'
        })
        assert resp.status_code == 302
        assert '/destination/1' in resp.headers['Location']

    def test_submitted_review_appears_on_destination_page(self, client):
        client.post('/reviews', data={
            'dest_id': '1',
            'username': 'bob',
            'comment': 'Loved the view!',
            'rating': '4'
        })
        resp = client.get('/destination/1')
        assert b'Loved the view!' in resp.data

    def test_review_id_increments(self, client):
        client.post('/reviews', data={
            'dest_id': '1',
            'username': 'u1',
            'comment': 'c1',
            'rating': '3'
        })
        client.post('/reviews', data={
            'dest_id': '2',
            'username': 'u2',
            'comment': 'c2',
            'rating': '4'
        })
        assert len(app_module.reviews_data) == 2
        assert app_module.reviews_data[0]['id'] == 1
        assert app_module.reviews_data[1]['id'] == 2

    def test_review_stores_correct_data(self, client):
        client.post('/reviews', data={
            'dest_id': '3',
            'username': 'charlie',
            'comment': 'Nice farm',
            'rating': '5'
        })
        review = app_module.reviews_data[0]
        assert review['dest_id'] == 3
        assert review['username'] == 'charlie'
        assert review['comment'] == 'Nice farm'
        assert review['rating'] == 5

    def test_multiple_reviews_same_destination(self, client):
        for i in range(3):
            client.post('/reviews', data={
                'dest_id': '1',
                'username': f'user{i}',
                'comment': f'comment{i}',
                'rating': str(i + 1)
            })
        dest_reviews = [r for r in app_module.reviews_data if r['dest_id'] == 1]
        assert len(dest_reviews) == 3

    def test_submit_review_missing_dest_id(self, client):
        resp = client.post('/reviews', data={
            'username': 'alice',
            'comment': 'No dest',
            'rating': '3'
        })
        assert resp.status_code == 400

    def test_submit_review_empty_username(self, client):
        resp = client.post('/reviews', data={
            'dest_id': '1',
            'username': '',
            'comment': 'Something',
            'rating': '3'
        })
        assert resp.status_code == 400

    def test_submit_review_empty_comment(self, client):
        resp = client.post('/reviews', data={
            'dest_id': '1',
            'username': 'alice',
            'comment': '',
            'rating': '3'
        })
        assert resp.status_code == 400

    def test_submit_review_invalid_rating(self, client):
        resp = client.post('/reviews', data={
            'dest_id': '1',
            'username': 'alice',
            'comment': 'test',
            'rating': '6'
        })
        assert resp.status_code == 400

    def test_submit_review_rating_below_1(self, client):
        resp = client.post('/reviews', data={
            'dest_id': '1',
            'username': 'alice',
            'comment': 'test',
            'rating': '0'
        })
        assert resp.status_code == 400

    def test_submit_review_nonexistent_destination(self, client):
        resp = client.post('/reviews', data={
            'dest_id': '9999',
            'username': 'alice',
            'comment': 'test',
            'rating': '3'
        })
        assert resp.status_code == 404

    def test_submit_review_missing_rating(self, client):
        resp = client.post('/reviews', data={
            'dest_id': '1',
            'username': 'alice',
            'comment': 'test'
        })
        assert resp.status_code == 400

    def test_submit_review_non_numeric_rating(self, client):
        resp = client.post('/reviews', data={
            'dest_id': '1',
            'username': 'alice',
            'comment': 'test',
            'rating': 'abc'
        })
        assert resp.status_code == 400


# ---------------------------------------------------------------------------
# Edit review
# ---------------------------------------------------------------------------
class TestEditReview:
    def _create_review(self, client, dest_id=1):
        client.post('/reviews', data={
            'dest_id': str(dest_id),
            'username': 'editor',
            'comment': 'Original',
            'rating': '3'
        })

    def test_edit_get_existing_review(self, client):
        self._create_review(client)
        resp = client.get('/reviews/edit/1')
        assert resp.status_code == 200
        assert b'Original' in resp.data

    def test_edit_nonexistent_review_returns_404(self, client):
        resp = client.get('/reviews/edit/999')
        assert resp.status_code == 404

    def test_edit_post_updates_review(self, client):
        self._create_review(client)
        resp = client.post('/reviews/edit/1', data={
            'comment': 'Updated comment',
            'rating': '5'
        })
        assert resp.status_code == 302
        review = app_module.reviews_data[0]
        assert review['comment'] == 'Updated comment'
        assert review['rating'] == 5

    def test_edit_preserves_other_fields(self, client):
        self._create_review(client, dest_id=2)
        client.post('/reviews/edit/1', data={
            'comment': 'Changed',
            'rating': '1'
        })
        review = app_module.reviews_data[0]
        assert review['username'] == 'editor'
        assert review['dest_id'] == 2

    def test_edit_redirects_to_destination(self, client):
        self._create_review(client, dest_id=4)
        resp = client.post('/reviews/edit/1', data={
            'comment': 'New',
            'rating': '2'
        })
        assert '/destination/4' in resp.headers['Location']

    def test_edit_empty_comment_returns_400(self, client):
        self._create_review(client)
        resp = client.post('/reviews/edit/1', data={
            'comment': '',
            'rating': '3'
        })
        assert resp.status_code == 400

    def test_edit_invalid_rating_returns_400(self, client):
        self._create_review(client)
        resp = client.post('/reviews/edit/1', data={
            'comment': 'Valid',
            'rating': '10'
        })
        assert resp.status_code == 400

    def test_edit_missing_rating_returns_400(self, client):
        self._create_review(client)
        resp = client.post('/reviews/edit/1', data={
            'comment': 'Valid'
        })
        assert resp.status_code == 400

    def test_edit_non_numeric_rating_returns_400(self, client):
        self._create_review(client)
        resp = client.post('/reviews/edit/1', data={
            'comment': 'Valid',
            'rating': 'xyz'
        })
        assert resp.status_code == 400


# ---------------------------------------------------------------------------
# Delete review
# ---------------------------------------------------------------------------
class TestDeleteReview:
    def _create_review(self, client, dest_id=1):
        client.post('/reviews', data={
            'dest_id': str(dest_id),
            'username': 'deleter',
            'comment': 'To be deleted',
            'rating': '2'
        })

    def test_delete_removes_review(self, client):
        self._create_review(client)
        assert len(app_module.reviews_data) == 1
        client.post('/reviews/delete/1')
        assert len(app_module.reviews_data) == 0

    def test_delete_redirects_to_destination(self, client):
        self._create_review(client, dest_id=5)
        resp = client.post('/reviews/delete/1')
        assert resp.status_code == 302
        assert '/destination/5' in resp.headers['Location']

    def test_delete_only_target_review(self, client):
        self._create_review(client, dest_id=1)
        self._create_review(client, dest_id=2)
        assert len(app_module.reviews_data) == 2
        client.post('/reviews/delete/1')
        assert len(app_module.reviews_data) == 1
        assert app_module.reviews_data[0]['id'] == 2

    def test_delete_nonexistent_review_returns_404(self, client):
        resp = client.post('/reviews/delete/999')
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Emergency route
# ---------------------------------------------------------------------------
class TestEmergencyRoute:
    def test_emergency_returns_200(self, client):
        resp = client.get('/emergency')
        assert resp.status_code == 200

    def test_emergency_contains_content(self, client):
        resp = client.get('/emergency')
        assert len(resp.data) > 0


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------
class TestErrorHandlers:
    def test_404_handler(self, client):
        resp = client.get('/nonexistent-page')
        assert resp.status_code == 404

    def test_400_handler_via_bad_review(self, client):
        resp = client.post('/reviews', data={
            'dest_id': 'not_a_number',
            'username': 'test',
            'comment': 'test',
            'rating': '3'
        })
        assert resp.status_code == 400
