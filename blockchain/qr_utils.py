import qrcode
import os
from datetime import datetime

class QRCodeGenerator:
    def __init__(self):
        self.qr_dir = 'static/qr_codes'
        os.makedirs(self.qr_dir, exist_ok=True)
    
    def generate_qr_code(self, asset_id, asset_name):
        """Generate QR code for an asset"""
        try:
            # Create QR code data (URL to scan the asset)
            qr_data = f"http://localhost:5000/scan/{asset_id}"
            
            # Create QR code instance
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            
            # Add data to QR code
            qr.add_data(qr_data)
            qr.make(fit=True)
            
            # Create image
            qr_image = qr.make_image(fill_color="black", back_color="white")
            
            # Save QR code
            filename = f"{asset_id}_{asset_name.replace(' ', '_')}.png"
            filepath = os.path.join(self.qr_dir, filename)
            qr_image.save(filepath)
            
            return True, filepath
        except Exception as e:
            return False, str(e)
    
    def get_qr_code_path(self, asset_id, asset_name):
        """Get the path to an existing QR code"""
        filename = f"{asset_id}_{asset_name.replace(' ', '_')}.png"
        filepath = os.path.join(self.qr_dir, filename)
        
        if os.path.exists(filepath):
            return filepath
        else:
            return None
    
    def delete_qr_code(self, asset_id, asset_name):
        """Delete QR code file"""
        try:
            filename = f"{asset_id}_{asset_name.replace(' ', '_')}.png"
            filepath = os.path.join(self.qr_dir, filename)
            
            if os.path.exists(filepath):
                os.remove(filepath)
                return True, "QR code deleted successfully"
            else:
                return False, "QR code file not found"
        except Exception as e:
            return False, str(e)
