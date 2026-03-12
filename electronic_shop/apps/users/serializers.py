from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'password']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
        # Only allow admin to create an 'admin' user
        request_user = self.context['request'].user
        if validated_data.get('role') == 'admin' and request_user.role != 'admin':
            raise serializers.ValidationError("Only admins can create admin users.")

        # Create user with hashed password
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
            role=validated_data['role']
        )
        return user

    def update(self, instance, validated_data):
        # Only admin can change role to 'admin'
        request_user = self.context['request'].user
        if 'role' in validated_data:
            if validated_data['role'] == 'admin' and request_user.role != 'admin':
                raise serializers.ValidationError("Only admins can assign admin role.")
        
        # Update password securely
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance