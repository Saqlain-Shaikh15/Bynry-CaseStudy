@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def low_stock_alerts(company_id):
    """
    Returns low stock alerts for a company.
    """

    try:
        alerts = []

        # Step 1: Get all inventory for this company
        results = db.session.execute("""
            SELECT 
                p.id AS product_id,
                p.name AS product_name,
                p.sku,
                p.low_stock_threshold,
                i.warehouse_id,
                w.name AS warehouse_name,
                i.quantity AS current_stock
            FROM products p
            JOIN inventory i ON p.id = i.product_id
            JOIN warehouses w ON i.warehouse_id = w.id
            WHERE p.company_id = :company_id
        """, {"company_id": company_id}).fetchall()

        for row in results:

            # Step 2: Skip if no threshold
            if row.low_stock_threshold is None:
                continue

            # Step 3: Check recent sales (last 30 days)
            sales_data = db.session.execute("""
                SELECT 
                    COALESCE(SUM(quantity), 0) as total_sold
                FROM sales
                WHERE product_id = :product_id
                AND warehouse_id = :warehouse_id
                AND created_at >= NOW() - INTERVAL '30 days'
            """, {
                "product_id": row.product_id,
                "warehouse_id": row.warehouse_id
            }).fetchone()

            total_sold = sales_data.total_sold

            # Skip if no recent sales
            if total_sold == 0:
                continue

            avg_daily_sales = total_sold / 30

            # Step 4: Check low stock condition
            if row.current_stock >= row.low_stock_threshold:
                continue

            # Step 5: Calculate days until stockout
            if avg_daily_sales > 0:
                days_until_stockout = int(row.current_stock / avg_daily_sales)
            else:
                days_until_stockout = None

            # Step 6: Get supplier info (first supplier)
            supplier = db.session.execute("""
                SELECT s.id, s.name, s.contact_info
                FROM suppliers s
                JOIN supplier_products sp ON s.id = sp.supplier_id
                WHERE sp.product_id = :product_id
                LIMIT 1
            """, {"product_id": row.product_id}).fetchone()

            alert = {
                "product_id": row.product_id,
                "product_name": row.product_name,
                "sku": row.sku,
                "warehouse_id": row.warehouse_id,
                "warehouse_name": row.warehouse_name,
                "current_stock": row.current_stock,
                "threshold": row.low_stock_threshold,
                "days_until_stockout": days_until_stockout,
                "supplier": {
                    "id": supplier.id if supplier else None,
                    "name": supplier.name if supplier else None,
                    "contact_email": supplier.contact_info if supplier else None
                } if supplier else None
            }

            alerts.append(alert)

        return {
            "alerts": alerts,
            "total_alerts": len(alerts)
        }, 200

    except Exception as e:
        return {"error": str(e)}, 500