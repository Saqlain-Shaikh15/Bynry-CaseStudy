@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json # Problem -> what if no data? Or returns none
    
    # Create new product
    product = Product(
        name=data['name'], # if no name -> error
        sku=data['sku'], # 1. if no sku -> error 2. Also, sku
        price=data['price'], # if no price -> error
        warehouse_id=data['warehouse_id'] 
    )
    
    db.session.add(product)
    db.session.commit()
    
    # Update inventory count
    inventory = Inventory(
        product_id=product.id,
        warehouse_id=data['warehouse_id'],
        quantity=data['initial_quantity']
    )
    
    db.session.add(inventory)
    db.session.commit() # 2 commits not required
    
    return {"message": "Product created", "product_id": product.id} # must return 201 for successful response
