from db.db_connection import db
from models.product import Product
from utils.image_utils import ImageUtils
import os


class ProductDAO:

    def _image_to_blob(self, image_field) -> bytes | None:
        """
        image_field can be:
          None, '', 'C:\\pics\\a.jpg', or raw bytes (already from DB)
        Returns bytes ready for the LONGBLOB column or None.
        """
        if not image_field:  # None or ''
            return None

        if isinstance(image_field, bytes):  # already bytes → reuse
            return image_field

        if isinstance(image_field, str) and os.path.isfile(image_field):
            ok, msg = ImageUtils.validate_image(image_field)
            if not ok:
                raise ValueError(f"Invalid image: {msg}")
            with open(image_field, 'rb') as fh:
                return fh.read()  # raw file → bytes

        # fallback – treat as path that does not exist
        raise ValueError("Image path does not exist")

    def create_product(self, product):
        blob = self._image_to_blob(product.image)

        query = """
            INSERT INTO products (category_id, name, description, price, stock, image)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        params = (
            product.category_id,
            product.name,
            product.description,
            product.price,
            product.stock,
            blob
        )
        return db.execute_query(query, params)

    def get_product_by_id(self, product_id):
        """Get a product by ID"""
        query = """
            SELECT id, category_id, name, description, price, stock, image, created_at
            FROM products
            WHERE id = %s
        """
        result = db.fetch_one(query, (product_id,))

        if result:
            return Product(
                product_id=result[0],
                category_id=result[1],
                name=result[2],
                description=result[3],
                price=result[4],
                stock=result[5],
                image=result[6],
                created_at=result[7]
            )
        return None

    def get_all_products(self):
        """Get all products"""
        query = """
            SELECT id, category_id, name, description, price, stock, image, created_at
            FROM products
        """
        results = db.fetch_all(query)

        products = []
        for result in results:
            products.append(Product(
                product_id=result[0],
                category_id=result[1],
                name=result[2],
                description=result[3],
                price=result[4],
                stock=result[5],
                image=result[6],
                created_at=result[7]
            ))
        return products

    def get_products_by_category(self, category_id):
        """Get products by category ID"""
        query = """
            SELECT id, category_id, name, description, price, stock, image, created_at
            FROM products
            WHERE category_id = %s
        """
        results = db.fetch_all(query, (category_id,))

        products = []
        for result in results:
            products.append(Product(
                product_id=result[0],
                category_id=result[1],
                name=result[2],
                description=result[3],
                price=result[4],
                stock=result[5],
                image=result[6],
                created_at=result[7]
            ))
        return products

    def get_products_by_name(self, name):
        """Get products by name (partial match)"""
        query = """
            SELECT id, category_id, name, description, price, stock, image, created_at
            FROM products
            WHERE name LIKE %s
        """
        results = db.fetch_all(query, (f"%{name}%",))

        products = []
        for result in results:
            products.append(Product(
                product_id=result[0],
                category_id=result[1],
                name=result[2],
                description=result[3],
                price=result[4],
                stock=result[5],
                image=result[6],
                created_at=result[7]
            ))
        return products

    def update_product(self, product):
        blob = self._image_to_blob(product.image)

        query = """
            UPDATE products
            SET category_id=%s, name=%s, description=%s,
                price=%s, stock=%s, image=%s
            WHERE id=%s
        """
        params = (
            product.category_id,
            product.name,
            product.description,
            product.price,
            product.stock,
            blob,
            product.id
        )
        return db.execute_query(query, params)

    def delete_product(self, product_id):
        """Delete a product"""
        query = "DELETE FROM products WHERE id = %s"
        return db.execute_query(query, (product_id,))

    def update_stock(self, product_id, new_stock):
        """Update product stock"""
        query = "UPDATE products SET stock = %s WHERE id = %s"
        return db.execute_query(query, (new_stock, product_id))
