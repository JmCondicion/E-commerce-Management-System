#!/usr/bin/env python3
"""
Pytest version of image handling tests
"""
import pytest
import tempfile
import os
from PIL import Image
from PIL import ImageDraw, ImageFont

# Add workspace to path
import sys
sys.path.append('/workspace')

from utils.image_utils import ImageUtils
from dao.product_dao import ProductDAO
from models.product import Product


@pytest.fixture
def test_image():
    """Create a test image for testing"""
    img = Image.new('RGB', (200, 200), color='red')
    draw = ImageDraw.Draw(img)
    draw.rectangle([50, 50, 150, 150], outline='white', width=3)
    draw.text((80, 95), "TEST", fill='white')
    
    temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
    img.save(temp_file.name, 'JPEG', quality=85)
    temp_file.close()
    
    yield temp_file.name
    
    # Cleanup
    if os.path.exists(temp_file.name):
        os.unlink(temp_file.name)


def test_image_validation(test_image):
    """Test image validation functionality"""
    is_valid, message = ImageUtils.validate_image(test_image)
    assert is_valid == True, f"Image validation failed: {message}"


def test_image_to_base64_conversion(test_image):
    """Test conversion to base64"""
    base64_str = ImageUtils.image_to_base64(test_image)
    assert base64_str is not None, "Base64 conversion failed"
    assert len(base64_str) > 0, "Base64 string is empty"


def test_base64_to_image_conversion(test_image):
    """Test conversion back to image"""
    base64_str = ImageUtils.image_to_base64(test_image)
    
    with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_out:
        success = ImageUtils.base64_to_image(base64_str, temp_out.name)
        assert success == True, "Base64 to image conversion failed"
        
        # Cleanup
        if os.path.exists(temp_out.name):
            os.unlink(temp_out.name)


def test_default_image_creation():
    """Test default image creation"""
    default_img = ImageUtils.get_default_image_base64()
    assert default_img is not None, "Default image creation failed"
    assert len(default_img) > 0, "Default image is empty"


@pytest.mark.integration
def test_product_dao_with_images(test_image):
    """Test ProductDAO with image handling"""
    # Create a product with an image
    product = Product(
        name="Test Product with Image",
        description="A product with an image for testing",
        price=29.99,
        stock=10,
        category_id=1,
        image=test_image
    )
    
    dao = ProductDAO()
    
    # Test create_product with image
    result = dao.create_product(product)
    assert result == True, "Product creation failed"
    
    if result:
        # Get the product back to verify image was stored as base64
        retrieved_product = dao.get_all_products()[-1]
        assert retrieved_product.name == "Test Product with Image"
        assert retrieved_product.image is not None, "Image not stored"
        assert isinstance(retrieved_product.image, str), "Image not stored as string"
        
        # Test update product with new image
        new_img_path = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False).name
        img = Image.new('RGB', (100, 100), color='blue')
        img.save(new_img_path, 'JPEG')
        
        retrieved_product.image = new_img_path
        retrieved_product.name = "Updated Product with New Image"
        
        update_result = dao.update_product(retrieved_product)
        assert update_result == True, "Product update failed"
        
        # Cleanup
        if os.path.exists(new_img_path):
            os.unlink(new_img_path)


def test_gui_integration_simulation(test_image):
    """Test GUI integration aspects"""
    # Convert to base64 (like DAO would store)
    base64_img = ImageUtils.image_to_base64(test_image)
    assert base64_img is not None, "Base64 conversion failed"
    
    # Convert back to image for display (like GUI would do)
    with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_display:
        success = ImageUtils.base64_to_image(base64_img, tmp_display.name)
        assert success == True, "GUI display simulation failed"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])