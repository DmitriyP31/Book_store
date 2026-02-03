from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app  
from flask_login import login_required, current_user
from app.models import Book, Genre, Review
from app.schemas import ReviewCreateSchema, validate_form_data, format_validation_errors
from app import db

bp = Blueprint('catalog', __name__, url_prefix='/catalog')


@bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('BOOKS_PER_PAGE', 12)
    
    books = Book.query.order_by(Book.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    
    genres = Genre.query.all()
    
    return render_template('catalog/index.html', books=books, genres=genres)


@bp.route('/genre/<int:genre_id>')
def genre(genre_id):
    genre = Genre.query.get_or_404(genre_id)
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('BOOKS_PER_PAGE', 12)
    
    books = genre.books.paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('catalog/genre.html', genre=genre, books=books)


@bp.route('/book/<int:book_id>')
def book_detail(book_id):
    book = Book.query.get_or_404(book_id)
    reviews = book.reviews.order_by(db.desc('created_at')).all()
    
    return render_template('catalog/book_detail.html', book=book, reviews=reviews)


@bp.route('/book/<int:book_id>/review', methods=['POST'])
@login_required
def add_review(book_id):
    book = Book.query.get_or_404(book_id)
    
    existing_review = Review.query.filter_by(user_id=current_user.id, book_id=book_id).first()
    
    if existing_review:
        flash('Вы уже оставили отзыв на эту книгу', 'warning')
        return redirect(url_for('catalog.book_detail', book_id=book_id))
    
    validated, errors = validate_form_data(ReviewCreateSchema, request.form.to_dict())
    
    if errors:
        error_message = format_validation_errors(errors)
        flash(error_message, 'danger')
        return redirect(url_for('catalog.book_detail', book_id=book_id))
    
    review = Review(
        user_id=current_user.id,
        book_id=book_id,
        rating=validated.rating,
        comment=validated.comment
    )
    
    db.session.add(review)
    
    book.update_rating(validated.rating)
    
    flash('Спасибо за ваш отзыв!', 'success')
    return redirect(url_for('catalog.book_detail', book_id=book_id))
