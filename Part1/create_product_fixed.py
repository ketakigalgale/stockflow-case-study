from flask import request, jsonify, g
from sqlalchemy.exc import IntegrityError
from decimal import Decimal, InvalidOperation
from functools import wraps

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated


@app.route('/api/products', methods=['POST'])
@require_auth
def create_product():

    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Invalid JSON'}), 400

    required = ['name', 'sku', 'price', 'warehouse_id']
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({'error': 'Missing fields', 'fields': missing}), 400

    try:
        price = Decimal(str(data['price']))
        if price < 0:
            return jsonify({'error': 'Invalid price'}), 400
    except:
        return jsonify({'error': 'Invalid price format'}), 400

    initial_quantity = data.get('initial_quantity', 0)

    warehouse = Warehouse.query.filter_by(
        id=data['warehouse_id'],
        company_id=g.current_user.company_id
    ).first()

    if not warehouse:
        return jsonify({'error': 'Access denied'}), 403

    if Product.query.filter_by(sku=data['sku']).first():
        return jsonify({'error': 'SKU exists'}), 409

    try:
        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=price
        )

        db.session.add(product)
        db.session.flush()

        inventory = Inventory(
            product_id=product.id,
            warehouse_id=data['warehouse_id'],
            quantity=initial_quantity
        )

        db.session.add(inventory)
        db.session.commit()

    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'DB error'}), 409

    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Server error'}), 500

    return jsonify({
        "message": "Product created",
        "product_id": product.id
    }), 201