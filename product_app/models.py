from django.db import models
from django.contrib.postgres.fields import ArrayField
from uuid import uuid4
from product_app.functions import resize_category_image, resize_product_image
from PIL import Image as PilImage
from io import BytesIO
from django.core.files.base import ContentFile
from django.core.exceptions import ValidationError

class AbstractTime(models.Model):
    """ For Every Database Table """
    created_at = models.DateTimeField("Created Date", auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class Category(AbstractTime):
    public_id = models.CharField(max_length=100,default="default", db_index=True)
    name = models.CharField(max_length=255, unique=True, db_index=True)
    description = models.TextField()
    image = models.ImageField(upload_to='category/', null=False, blank=False)

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Generate the public ID based on field1 and field2
        public_id_str = f"{self.name.replace(' ', '-').replace('/', '-')}"
        public_id_str = ''.join(char for char in public_id_str if char.isalnum() or char in ['-', '_'])
        self.public_id = public_id_str.lower()
        
        # Open the uploaded image
        img = PilImage.open(self.image)

        # Resize the image if necessary
        img = resize_product_image(img)

        # Save the resized image to a BytesIO object
        img_io = BytesIO()
        img_format = img.format if img.format else 'JPEG'
        img.save(img_io, format=img_format, quality=85)
        
        img_file = ContentFile(img_io.getvalue(), name=self.image.name)

        # Update the image field
        self.image = img_file


        super().save(*args, **kwargs)

class Subcategory(AbstractTime):
    public_id = models.CharField(max_length=100,default="default", db_index=True)
    name = models.CharField(max_length=255, unique=False, db_index=True)
    description = models.TextField()
    image = models.ImageField(upload_to='sub_category/', null=False, blank=False)  # Store image as binary data
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='subcategories')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['public_id', 'category'], name='unique_subcategory_public_id_category')
        ]

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Generate the public ID based on field1 and field2
        public_id_str = f"{self.name.replace(' ', '-').replace('/', '-')}"
        public_id_str = ''.join(char for char in public_id_str if char.isalnum() or char in ['-', '_'])
        self.public_id = public_id_str.lower()
        
        # Open the uploaded image
        img = PilImage.open(self.image)

        # Resize the image if necessary
        img = resize_product_image(img)

        # Save the resized image to a BytesIO object
        img_io = BytesIO()
        img_format = img.format if img.format else 'JPEG'
        img.save(img_io, format=img_format, quality=85)
        
        img_file = ContentFile(img_io.getvalue(), name=self.image.name)

        # Update the image field
        self.image = img_file


        super().save(*args, **kwargs)
        

class Product(AbstractTime):
    public_id = models.CharField(max_length=100,default="default",db_index=True)
    name = models.CharField(max_length=255, unique=False)
    description = models.TextField()
    accessory = models.TextField(null=True, blank=True)
    discount_regular = models.FloatField(null=False, blank=False, default=0.0)  
    discount_premium = models.FloatField(null=False, blank=False, default=0.0)  
    subcategory = models.ForeignKey(Subcategory, on_delete=models.CASCADE, related_name='products')
    created_at = models.DateTimeField(db_index=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['public_id', 'subcategory'], name='unique_product_public_id_subcategory')
        ]
        
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Generate the public ID based on field1 and field2
        public_id_str = f"{self.name.replace(' ', '-').replace('/', '-')}"
        public_id_str = ''.join(char for char in public_id_str if char.isalnum() or char in ['-', '_'])
        self.public_id = public_id_str.lower()

        super().save(*args, **kwargs)

class ProductFeature(AbstractTime):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='features')
    value = models.TextField()


class ProductType(AbstractTime):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_type')
    name = models.CharField(max_length=255)
    unit_type = models.CharField(max_length=255)
    price = models.FloatField(null=False, blank=False)
    currency = models.CharField(max_length=3, choices=[('KD', 'KD')])
    stock_quantity = models.PositiveIntegerField()
    
    def __str__(self):
        return f"{self.product.name}-{self.name}"
    
    def clean(self):
        super().clean()  # Call the base class clean method
        if self.price <= 0:
            raise ValidationError({'price': 'Price must be greater than 0.'})

class ProductImage(AbstractTime):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/', null=False, blank=False)
    alt_text = models.CharField(max_length=255)
    
    def save(self, *args, **kwargs):
        # Open the uploaded image
        img = PilImage.open(self.image)

        # Resize the image if necessary
        img = resize_product_image(img)

        # Save the resized image to a BytesIO object
        img_io = BytesIO()
        img_format = img.format if img.format else 'JPEG'
        img.save(img_io, format=img_format, quality=85)
        
        img_file = ContentFile(img_io.getvalue(), name=self.image.name)

        # Update the image field
        self.image = img_file

        # Call the parent save method
        super().save(*args, **kwargs)
    

class ProductSpecification(AbstractTime):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='specifications')
    name = models.CharField(max_length=255)
    value = models.CharField(max_length=255, null=True, blank=True)


class Banner(AbstractTime):
    position_choice = (
        ('top', 'top'),
        ('mid', 'mid'),
        ('bottom', 'bottom')
    )
    image = models.ImageField(upload_to='banners/', null=False, blank=False)
    position = models.CharField(max_length=255, choices=position_choice, null=False, blank=False)
    
    def save(self, *args, **kwargs):
        # Open the uploaded image
        img = PilImage.open(self.image)

        # Resize the image if necessary
        img = resize_category_image(img)

        # Save the resized image to a BytesIO object
        img_io = BytesIO()
        img_format = img.format if img.format else 'JPEG'
        img.save(img_io, format=img_format, quality=85)
        
        img_file = ContentFile(img_io.getvalue(), name=self.image.name)

        # Update the image field
        self.image = img_file

        # Call the parent save method
        super().save(*args, **kwargs)
