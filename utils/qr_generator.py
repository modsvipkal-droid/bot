import re
from typing import Union

import qrcode
from PIL import Image

UPI_PATTERN: re.Pattern = re.compile(r"^[\w.-]+@[\w.-]+$")


def validate_upi_id(upi_id: str) -> bool:
    return bool(UPI_PATTERN.match(upi_id.strip()))


def validate_amount(amount: str) -> Union[float, bool]:
    try:
        val = float(amount)
        if val <= 0:
            return False
        return val
    except (ValueError, TypeError):
        return False


def generate_upi_qr(upi_id: str, amount: float) -> bytes:
    uri = f"upi://pay?pa={upi_id}&pn=Payment&am={amount}&cu=INR"

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(uri)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    pil_img = img.get_image()
    pil_img = pil_img.resize((600, 600), Image.LANCZOS)

    from io import BytesIO
    bio = BytesIO()
    pil_img.save(bio, format="PNG")
    return bio.getvalue()
