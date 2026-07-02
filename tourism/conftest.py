import pytest
from app import app as flask_app, reviews_data


@pytest.fixture
def app():
    flask_app.config['TESTING'] = True
    yield flask_app


@pytest.fixture(autouse=True)
def clear_reviews():
    """Reset review state before each test."""
    import app as app_module
    app_module.reviews_data.clear()
    app_module.review_id_counter = 1


@pytest.fixture
def client(app):
    return app.test_client()
