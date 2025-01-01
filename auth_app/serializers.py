import re
from rest_framework import serializers
from auth_app.models import User, Address


class RegistrationSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = '__all__'
        
    def validate_phone(self, value):
        if not value:
            return value
        
        if not re.match(r'^\+?1?\d{9,15}$', value):
            raise serializers.ValidationError("Phone number must be in the format: '+999999999'. Up to 15 digits allowed.")
        return value
    
    def create(self, validated_data):
        password = validated_data.pop('password', None)
        validated_data.pop('user_permissions',None)
        validated_data.pop('groups',None)
        validated_data.pop('is_active',None)
        instance = self.Meta.model(**validated_data)
        
        if password is not None:
            instance.set_password(password)
        instance.save()
        return instance


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        
        model = User
        fields = ('name','email','phone', 'id', )

    def update(self, instance, validated_data):
        if validated_data.get('password') is not None:
            password = validated_data.pop('password', None)
            if password is not None:
                instance.set_password(password)
        instance.name = validated_data.get('name', instance.name)
        instance.email = validated_data.get('email', instance.email)
        instance.phone = validated_data.get('phone', instance.phone)
        instance.save()

        return instance


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = [
            'id', 'user', 'name', 'email', 'phone', 
            'address', 'city', 'state', 'country', 'zip_code'
        ]
        read_only_fields = ['id', 'user']

    def create(self, validated_data):
        request = self.context.get('request')
        if request and (user := request.user) and user.is_authenticated:
            validated_data["user_id"] = user.id
            
        return Address.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for field, value in validated_data.items():
            setattr(instance, field, value)
            
        instance.save()
        return instance