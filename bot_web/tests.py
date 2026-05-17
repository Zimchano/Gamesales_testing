import pytest
from django.test import Client
from bot_web.models import Games, Genre, Developer, Publisher, Tags, Localization

@pytest.fixture
def test_data(db):
    """Подготовка тестовых данных"""
    genre = Genre.objects.create(Genre_name="Action")
    developer = Developer.objects.create(Developers_name="Team Cherry")
    publisher = Publisher.objects.create(Publishers_name="Test Publisher")
    tag = Tags.objects.create(Tag_name="Test Tag")
    localization = Localization.objects.create(Voice="Полная")
    
    games = []
    for i in range(10):
        game = Games.objects.create(
            Name_game=f"Test Game {i}",
            genre=genre,
            developer=developer,
            publisher=publisher,
            tags=tag,
            localization=localization
        )
        games.append(game)
    
    return {'games': games, 'genre': genre, 'developer': developer}

@pytest.mark.django_db
def test_random_game(test_data):
    """Тест случайной игры"""
    client = Client()
    response = client.post(
        '/api/message/',
        {'type': 'random_game'},
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.json()
    assert 'response' in data

@pytest.mark.django_db
def test_count_games(test_data):
    """Тест подсчёта игр"""
    client = Client()
    response = client.post(
        '/api/message/',
        {'type': 'count_games'},
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.json()
    assert data['response'] == "Всего игр: 10"

@pytest.mark.django_db
def test_filter_by_genre(test_data):
    """Тест поиска по жанру"""
    client = Client()
    response = client.post(
        '/api/message/',
        {'type': 'genre', 'value': 'Action'},
        content_type='application/json'
    )
    assert response.status_code == 200

@pytest.mark.django_db
def test_filter_by_nonexistent_genre(test_data):
    """Тест поиска по несуществующему жанру"""
    client = Client()
    response = client.post(
        '/api/message/',
        {'type': 'genre', 'value': 'ВыдуманныйЖанр123'},
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.json()
    assert data['response'] == "Игры не найдены"

@pytest.mark.django_db
def test_filter_by_existing_developer(test_data):
    """Тест поиска по существующему разработчику"""
    client = Client()
    response = client.post(
        '/api/message/',
        {'type': 'developer', 'value': 'Team Cherry'},
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.json()
    assert "Test Game" in data['response']

@pytest.mark.django_db
def test_add_new_game(test_data):
    """Тест добавления новой игры"""
    client = Client()
    game_data = {
        'name': 'New Test Game',
        'genre': 'Action',
        'developer': 'New Dev',
        'publisher': 'New Pub',
        'tags': 'New Tag',
        'localization': 'Полная'
    }
    response = client.post(
        '/api/message/',
        {'type': 'add_game', 'value': game_data},
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.json()
    assert 'добавлена' in data['response'] or 'есть' in data['response']

@pytest.mark.django_db
def test_add_duplicate_game(test_data):
    """Тест добавления дубликата"""
    client = Client()
    game_data = {
        'name': 'Test Game 0',
        'genre': 'Action',
        'developer': 'Team Cherry',
        'publisher': 'Test Publisher',
        'tags': 'Test Tag',
        'localization': 'Полная'
    }
    response = client.post(
        '/api/message/',
        {'type': 'add_game', 'value': game_data},
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.json()
    assert 'есть' in data['response']
