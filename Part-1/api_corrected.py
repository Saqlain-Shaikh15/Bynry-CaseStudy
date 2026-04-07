@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.get_json()

    if not data:
        return {"error": "Invalid JSON"}, 400

    try:
        # Creating product
        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=data['price']  # supports decimal
        )

        db.session.add(product)
        db.session.flush()  # get product_id before commit

        # Creating inventory for multiple warehouses
        for item in data.get('inventory', []): # Looping over all warehouse_id
            inventory = Inventory(
                product_id=product.id,
                warehouse_id=item['warehouse_id'],
                quantity=item['quantity']
            )
            db.session.add(inventory)

        db.session.commit() # single commit to database -> Better than two in the original code

        return {
            "message": "Product created",
            "product_id": product.id
        }, 201

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500