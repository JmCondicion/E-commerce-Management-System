import os
import base64
import io
from PIL import Image, ImageDraw, ImageFont, ImageTk
import customtkinter as ctk


class ImageUtils:
    """Utility functions for handling images in the application"""

    # Maximum file size: 5 MB
    MAX_FILE_SIZE = 5 * 1024 * 1024

    # Allowed image extensions
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp'}

    # ------------------------------------------------------------------
    #  NEW – high-DPI safe converter
    # ------------------------------------------------------------------
    @staticmethod
    def tk_photo_to_ctk(photo: ImageTk.PhotoImage, size=(120, 120)) -> ctk.CTkImage:
        """PIL PhotoImage → CTkImage (high-DPI safe)."""
        # CTkImage needs a PIL image object, not the PhotoImage wrapper
        pil_image = ImageTk.getimage(photo)
        return ctk.CTkImage(pil_image, size=size)

    # ------------------------------------------------------------------
    #  LONGBLOB → PhotoImage (kept for quick fallback)
    # ------------------------------------------------------------------
    @staticmethod
    def blob_to_photoimage(blob: bytes, size=(120, 120)) -> ImageTk.PhotoImage | None:
        """Raw BLOB → Tkinter PhotoImage."""
        if not blob:
            return None
        try:
            img = Image.open(io.BytesIO(blob)).convert('RGB')
            img.thumbnail(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        except Exception:
            return None

    # ------------------------------------------------------------------
    #  BLOB → CTkImage  (use this to avoid the warning)
    # ------------------------------------------------------------------
    @staticmethod
    def blob_to_ctk_image(blob: bytes, size=(120, 120)) -> ctk.CTkImage | None:
        """Raw BLOB → CTkImage (no high-DPI warning)."""
        if not blob:
            return None
        try:
            img = Image.open(io.BytesIO(blob)).convert('RGB')
            img.thumbnail(size, Image.Resampling.LANCZOS)
            return ctk.CTkImage(img, size=size)
        except Exception:
            return None

    # ------------------------------------------------------------------
    #  existing helpers (unchanged)
    # ------------------------------------------------------------------
    @staticmethod
    def _fix_padding(s: str) -> str:
        if ',' in s:
            s = s.split(',', 1)[1]
        s = s.strip()
        return s + '=' * (-len(s) % 4)

    @staticmethod
    def validate_image(file_path):
        if not os.path.exists(file_path):
            return False, "File does not exist"
        _, ext = os.path.splitext(file_path.lower())
        if ext not in ImageUtils.ALLOWED_EXTENSIONS:
            return False, f"Invalid extension. Allowed: {', '.join(ImageUtils.ALLOWED_EXTENSIONS)}"
        if os.path.getsize(file_path) > ImageUtils.MAX_FILE_SIZE:
            return False, f"File too large. Max: {ImageUtils.MAX_FILE_SIZE // (1024 * 1024)} MB"
        try:
            with Image.open(file_path) as img:
                img.verify()
            return True, "Valid image"
        except Exception as e:
            return False, f"Invalid image file: {e}"

    @staticmethod
    def image_to_base64(image_path):
        if not image_path or not os.path.exists(image_path):
            return None
        try:
            with Image.open(image_path) as img:
                if img.mode in ('RGBA', 'LA', 'P'):
                    img = img.convert('RGB')
                img.thumbnail((800, 800), Image.Resampling.LANCZOS)
                buffer = io.BytesIO()
                img.save(buffer, format='JPEG', quality=85)
                return base64.b64encode(buffer.getvalue()).decode('utf-8')
        except Exception as e:
            print(f"Error converting image to base64: {e}")
            return None

    @staticmethod
    def base64_to_image(base64_string, output_path):
        if not base64_string:
            return False
        try:
            img_bytes = base64.b64decode(ImageUtils._fix_padding(base64_string))
            Image.open(io.BytesIO(img_bytes)).save(output_path, 'JPEG', quality=85)
            return True
        except Exception as e:
            print(f"Error converting base64 to image: {e}")
            return False

    @staticmethod
    def create_thumbnail(base64_string, size=(120, 120)):
        if not base64_string:
            return None
        try:
            img = Image.open(io.BytesIO(base64.b64decode(ImageUtils._fix_padding(base64_string))))
            img.thumbnail(size, Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=85)
            return base64.b64encode(buffer.getvalue()).decode('utf-8')
        except Exception as e:
            print(f"Error creating thumbnail: {e}")
            return None

    @staticmethod
    def get_default_image_base64():
        img = Image.new('RGB', (200, 200), color='lightgray')
        draw = ImageDraw.Draw(img)
        draw.rectangle([50, 50, 150, 150], outline='darkgray', width=3)
        draw.text((90, 95), "📷", font=ImageFont.load_default(), fill='darkgray')
        buffer = io.BytesIO()
        img.save(buffer, format='JPEG', quality=85)
        return base64.b64encode(buffer.getvalue()).decode('utf-8')