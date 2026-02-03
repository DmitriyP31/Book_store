from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.models import Book, CartItem
from app.schemas import CartAddItemSchema, CartUpdateItemSchema, validate_form_data, format_validation_errors

bp = Blueprint('cart', __name__, url_prefix='/cart')


@bp.route('/')
@login_required
def index():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(item.subtotal for item in cart_items)
    
    return render_template('cart/index.html', cart_items=cart_items, total=total)


@bp.route('/add/<int:book_id>', methods=['POST'])
@login_required
def add_to_cart(book_id):
    book = Book.query.get_or_404(book_id)
    
    if not book.in_stock:
        flash('К сожалению, эта книга отсутствует на складе', 'warning')
        return redirect(url_for('catalog.book_detail', book_id=book_id))
    
    validated, errors = validate_form_data(CartAddItemSchema, request.form.to_dict())
    
    if errors:
        error_message = format_validation_errors(errors)
        flash(error_message, 'danger')
        return redirect(url_for('catalog.book_detail', book_id=book_id))
    
    if validated.quantity > book.stock_quantity:
        flash(f'На складе доступно только {book.stock_quantity} шт.', 'warning')
        return redirect(url_for('catalog.book_detail', book_id=book_id))
    
    cart_item = CartItem.query.filter_by(
        user_id=current_user.id,
        book_id=book_id
    ).first()
    
    if cart_item:
        new_quantity = cart_item.quantity + validated.quantity
        if new_quantity > book.stock_quantity:
            flash(f'Невозможно добавить. На складе доступно только {book.stock_quantity} шт.', 'warning')
            return redirect(url_for('catalog.book_detail', book_id=book_id))
        cart_item.quantity = new_quantity
    else:
        cart_item = CartItem(
            user_id=current_user.id,
            book_id=book_id,
            quantity=validated.quantity
        )
        db.session.add(cart_item)
    
    db.session.commit()
    flash(f'"{book.title}" добавлена в корзину', 'success')
    return redirect(url_for('catalog.book_detail', book_id=book_id))


@bp.route('/update/<int:item_id>', methods=['POST'])
@login_required
def update_quantity(item_id):
    cart_item = CartItem.query.get_or_404(item_id)
    
    if cart_item.user_id != current_user.id:
        abort(403)
    
    validated, errors = validate_form_data(CartUpdateItemSchema, request.form.to_dict())
    
    if errors:
        error_message = format_validation_errors(errors)
        flash(error_message, 'danger')
        return redirect(url_for('cart.index'))

    if validated.quantity > 0 and validated.quantity > cart_item.book.stock_quantity:
        flash(f'На складе доступно только {cart_item.book.stock_quantity} шт.', 'warning')
        return redirect(url_for('cart.index'))
    
    if validated.quantity > 0:
        cart_item.quantity = validated.quantity
        db.session.commit()
        flash('Количество обновлено', 'success')
    else:
        book_title = cart_item.book.title
        db.session.delete(cart_item)
        db.session.commit()
        flash(f'"{book_title}" удалена из корзины', 'info')
    
    return redirect(url_for('cart.index'))


@bp.route('/remove/<int:item_id>', methods=['POST'])
@login_required
def remove_from_cart(item_id):
    cart_item = CartItem.query.get_or_404(item_id)
    
    if cart_item.user_id != current_user.id:
        abort(403)
    
    book_title = cart_item.book.title
    db.session.delete(cart_item)
    db.session.commit()
    
    flash(f'"{book_title}" удалена из корзины', 'info')
    return redirect(url_for('cart.index'))


@bp.route('/clear', methods=['POST'])
@login_required
def clear_cart():
    CartItem.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    
    flash('Корзина очищена', 'info')
    return redirect(url_for('cart.index'))
