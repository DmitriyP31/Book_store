from flask import Blueprint, render_template, request, flash
from app.models import Book, Genre
from app.schemas import SearchQuerySchema, validate_form_data
from sqlalchemy import or_

bp = Blueprint('main', __name__)


@bp.route('/')
@bp.route('/index')
def index():
    featured_books = Book.query.filter_by(is_featured=True).order_by(Book.rating_count.desc()).limit(3).all()
    
    if len(featured_books) < 3:
        additional_books = Book.query\
            .filter(Book.id.notin_([b.id for b in featured_books]))\
            .order_by((Book.rating_sum / (Book.rating_count + 1)).desc())\
            .limit(3 - len(featured_books))\
            .all()
        featured_books.extend(additional_books)
    
    genres = Genre.query.all()
    
    return render_template('index.html', featured_books=featured_books, genres=genres)


@bp.route('/search')
def search():
    query = request.args.get('q', '')
    books = []
    
    if query:
        validated, errors = validate_form_data(SearchQuerySchema, {'q': query})
        
        if errors:
            flash('Поисковый запрос слишком короткий (минимум 2 символа)', 'warning')
        else:
            search_pattern = f'%{validated.q}%'
            books = Book.query.filter(
                or_(
                    Book.title.ilike(search_pattern),
                    Book.author.ilike(search_pattern)
                )
            ).all()
    
    return render_template('search.html', books=books, query=query)
