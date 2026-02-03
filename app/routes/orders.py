from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.models import Order, OrderItem, CartItem
from app.schemas import OrderCheckoutSchema, validate_form_data, format_validation_errors

bp = Blueprint('orders', __name__, url_prefix='/orders')


@bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    
    if not cart_items:
        flash('Ваша корзина пуста', 'warning')
        return redirect(url_for('cart.index'))
    
    if request.method == 'POST':
        validated, errors = validate_form_data(OrderCheckoutSchema, request.form.to_dict())
        
        if errors:
            error_message = format_validation_errors(errors)
            flash(error_message, 'danger')
            total = sum(item.subtotal for item in cart_items)
            return render_template('orders/checkout.html', cart_items=cart_items, total=total)
        
        try:
            validated.validate_address_required()
        except ValueError as e:
            flash(str(e), 'danger')
            total = sum(item.subtotal for item in cart_items)
            return render_template('orders/checkout.html', cart_items=cart_items, total=total)
        
        for cart_item in cart_items:
            if cart_item.quantity > cart_item.book.stock_quantity:
                flash(
                    f'Недостаточно "{cart_item.book.title}" на складе. '
                    f'Доступно: {cart_item.book.stock_quantity} шт.',
                    'danger'
                )
                return redirect(url_for('cart.index'))
        
        total = sum(item.subtotal for item in cart_items)
        
        order = Order(
            user_id=current_user.id,
            delivery_type=validated.delivery_type,
            delivery_address=validated.delivery_address if validated.delivery_type == 'delivery' else None,
            total_amount=total,
            status='pending'
        )
        
        db.session.add(order)
        db.session.flush() 
        
        for cart_item in cart_items:
            order_item = OrderItem(
                order_id=order.id,
                book_id=cart_item.book_id,
                quantity=cart_item.quantity,
                price=cart_item.book.price  
            )
            db.session.add(order_item)
            
            cart_item.book.stock_quantity -= cart_item.quantity
        
        CartItem.query.filter_by(user_id=current_user.id).delete()
        
        db.session.commit()
        
        flash(f'Заказ #{order.id} успешно оформлен!', 'success')
        return redirect(url_for('orders.order_detail', order_id=order.id))
    
    total = sum(item.subtotal for item in cart_items)
    return render_template('orders/checkout.html', cart_items=cart_items, total=total)


@bp.route('/')
@login_required
def index():
    orders = Order.query.filter_by(user_id=current_user.id)\
        .order_by(Order.created_at.desc())\
        .all()
    
    return render_template('orders/index.html', orders=orders)


@bp.route('/<int:order_id>')
@login_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    
    if order.user_id != current_user.id:
        abort(403)
    
    return render_template('orders/order_detail.html', order=order)


@bp.route('/<int:order_id>/cancel', methods=['POST'])
@login_required
def cancel_order(order_id):
    order = Order.query.get_or_404(order_id)
    
    if order.user_id != current_user.id:
        abort(403)
    
    if order.status not in ['pending', 'confirmed']:
        flash('Этот заказ уже нельзя отменить', 'warning')
        return redirect(url_for('orders.order_detail', order_id=order_id))
    
    for item in order.items:
        item.book.stock_quantity += item.quantity
    
    order.status = 'cancelled'
    db.session.commit()
    
    flash(f'Заказ #{order.id} отменен', 'info')
    return redirect(url_for('orders.order_detail', order_id=order_id))
