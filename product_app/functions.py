from PIL import Image as PilImage

def resize_product_image(img):
        """Resize the image to maintain a 1:1 aspect ratio."""
        
        width, height = img.size
        aspect_ratio = width / height

        if aspect_ratio != 1:
            # Calculate the new dimensions
            if aspect_ratio > 1:  
                new_width = height
                new_height = height
            else:
                new_width = width
                new_height = width

            # Resize the image
            img = img.resize((int(new_width), int(new_height)), PilImage.Resampling.LANCZOS)
            if img.mode == 'RGBA':
                img = img.convert('RGB')
                
            return img
        return img
    
    
def resize_category_image(img):
        """Resize the image to maintain a 16:9 aspect ratio."""
        width, height = img.size
        aspect_ratio = width / height

        if aspect_ratio != 16 / 9:
            # Calculate the new dimensions
            if aspect_ratio > (16 / 9):  # Wider than 16:9
                new_width = height * (16 / 9)
                new_height = height
            else:  # Taller than 16:9
                new_width = width
                new_height = width * (9 / 16)

            # Resize the image
            img = img.resize((int(new_width), int(new_height)), PilImage.Resampling.LANCZOS)
            if img.mode == 'RGBA':
                img = img.convert('RGB')
                
            return img
        return img