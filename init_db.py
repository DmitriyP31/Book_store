from app import create_app, db
from app.models import User, Book, Genre

app = create_app()


def init_database():
    with app.app_context():
        db.drop_all()
        db.create_all()
        
        genres_data = [
            {'name': 'Фантастика', 'description': 'Научная и космическая фантастика'},
            {'name': 'Детектив', 'description': 'Детективные романы и триллеры'},
            {'name': 'Роман', 'description': 'Романтические истории'},
            {'name': 'Классика', 'description': 'Классическая литература'},
            {'name': 'Фэнтези', 'description': 'Фэнтези и волшебные миры'},
            {'name': 'Бизнес', 'description': 'Деловая литература'},
            {'name': 'Психология', 'description': 'Психология и саморазвитие'},
            {'name': 'История', 'description': 'Исторические книги'},
        ]
        
        genres = {}
        for genre_data in genres_data:
            genre = Genre(**genre_data)
            db.session.add(genre)
            genres[genre_data['name']] = genre
        
        db.session.commit()
        
        books_data = [
            {
                "title": "Мир будущего",
                "author": "Рэй Брэдбери",
                "price": 1153.76,
                "description": "Увлекательное приключение с неожиданным концом.",
                "year": 1965,
                'stock_quantity': 15,
                "genres": [genres['Психология']]
            },

            {
                'title': '1984',
                'author': 'Джордж Оруэлл',
                'description': 'Антиутопия о тоталитарном обществе будущего',
                'price': 450.00,
                'year': 1949,
                'stock_quantity': 15,
                'is_featured': True,
                'genres': [genres['Классика'], genres['Фантастика']]
            },
            {
                'title': 'Мастер и Маргарита',
                'author': 'Михаил Булгаков',
                'description': 'Роман о дьяволе, посетившем Москву',
                'price': 520.00,
                'year': 1967,
                'stock_quantity': 20,
                'is_featured': True,
                'genres': [genres['Классика'], genres['Фантастика']]
            },
            {
                'title': 'Убийство в Восточном экспрессе',
                'author': 'Агата Кристи',
                'description': 'Знаменитый детектив Эркюля Пуаро',
                'price': 380.00,
                'year': 1934,
                'stock_quantity': 12,
                'is_featured': True,
                'genres': [genres['Детектив']]
            },
            {
                'title': 'Гарри Поттер и философский камень',
                'author': 'Дж.К. Роулинг',
                'description': 'Первая книга о юном волшебнике',
                'price': 650.00,
                'year': 1997,
                'stock_quantity': 25,
                'genres': [genres['Фэнтези']]
            },
            {
                'title': 'Война и мир',
                'author': 'Лев Толстой',
                'description': 'Эпопея о судьбах людей в эпоху войн',
                'price': 890.00,
                'year': 1869,
                'stock_quantity': 8,
                'genres': [genres['Классика'], genres['История']]
            },
            {
                'title': 'Думай медленно... решай быстро',
                'author': 'Даниэль Канеман',
                'description': 'Книга о том, как мы принимаем решения',
                'price': 720.00,
                'year': 2011,
                'stock_quantity': 18,
                'genres': [genres['Психология'], genres['Бизнес']]
            },
            {
                'title': 'Анна Каренина',
                'author': 'Лев Толстой',
                'description': 'История любви и трагедии',
                'price': 550.00,
                'year': 1877,
                'stock_quantity': 10,
                'genres': [genres['Классика'], genres['Роман']]
            },
            {
                'title': 'Властелин колец',
                'author': 'Дж.Р.Р. Толкин',
                'description': 'Эпическая фэнтези-сага',
                'price': 1200.00,
                'year': 1954,
                'stock_quantity': 14,
                'genres': [genres['Фэнтези']]
            },
            {
                'title': 'Преступление и наказание',
                'author': 'Федор Достоевский',
                'description': 'Психологический роман о преступлении',
                'price': 480.00,
                'year': 1866,
                'stock_quantity': 16,
                'genres': [genres['Классика']]
            },
            {
                'title': 'Тонкое искусство пофигизма',
                'author': 'Марк Мэнсон',
                'description': 'Парадоксальный способ жить счастливо',
                'price': 420.00,
                'year': 2016,
                'stock_quantity': 22,
                'genres': [genres['Психология']]
            },
            {
                'title': 'Граф Монте-Кристо',
                'author': 'Александр Дюма',
                'description': 'История мести и справедливости',
                'price': 680.00,
                'year': 1844,
                'stock_quantity': 11,
                'genres': [genres['Классика']]
            },
            {
                'title': 'Дюна',
                'author': 'Фрэнк Герберт',
                'description': 'Космическая опера о планете Арракис',
                'price': 750.00,
                'year': 1965,
                'stock_quantity': 13,
                'genres': [genres['Фантастика']]
            },
            {
                "title": "Лабиринт гнева",
                "author": "Айзек Азимов",
                "description": "Увлекательное приключение с неожиданным концом.",
                "price": 894.66,
                "year": 1978,
                'stock_quantity': 10,              
                'genres': [genres['Фантастика']],
            }
        ]
              
        for book_data in books_data:
            book_genres = book_data.pop('genres')
            book = Book(**book_data)
            book.genres.extend(book_genres)
            db.session.add(book)
        
        db.session.commit()
        
        test_user = User(
            first_name='Иван',
            last_name='Петров',
            email='test@example.com',
            phone='+7 (999) 123-45-67',
            is_verified=True
        )
        test_user.set_password('password123')
        db.session.add(test_user)
        db.session.commit()
        
        
        print("\nБаза данных успешно инициализирована!")
        print("\nТестовый пользователь:")
        print("Email: test@example.com")
        print("Пароль: password123")
        print("\n" + "="*50)


if __name__ == '__main__':
    init_database()
