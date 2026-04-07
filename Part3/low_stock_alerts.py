from flask import jsonify, g
from datetime import datetime, timedelta

@app.route('/api/companies/<int:company_id>/alerts/low-stock')
@require_auth
def low_stock_alerts(company_id):

    if g.current_user.company_id != company_id:
        return jsonify({'error': 'Forbidden'}), 403

    threshold = 10
    since = datetime.utcnow() - timedelta(days=30)

    alerts = []

    inventories = Inventory.query.join(Product).join(Warehouse)\
        .filter(Warehouse.company_id == company_id).all()

    for inv in inventories:
        if inv.quantity < threshold:
            alerts.append({
                "product_id": inv.product.id,
                "product_name": inv.product.name,
                "sku": inv.product.sku,
                "warehouse_id": inv.warehouse.id,
                "warehouse_name": inv.warehouse.name,
                "current_stock": inv.quantity,
                "threshold": threshold,
                "days_until_stockout": None,
                "supplier": None
            })

    return jsonify({
        "alerts": alerts,
        "total_alerts": len(alerts)
    })