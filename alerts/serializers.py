from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Team, Alert, NotificationDelivery, UserAlertPreference

class TeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ['id','name']

class AlertSerializer(serializers.ModelSerializer):
    """Serializer for Alert, future-proof for delivery channels and visibility."""
    visible_teams = TeamSerializer(many=True, read_only=True)
    visible_team_ids = serializers.PrimaryKeyRelatedField(queryset=Team.objects.all(), many=True, write_only=True, required=False)
    visible_user_ids = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), many=True, write_only=True, required=False, source='visible_users')

    class Meta:
        model = Alert
        fields = [
            'id','title','message','severity','delivery_type','start','expiry',
            'reminder_enabled','reminder_frequency_minutes',
            'visible_to_org','visible_teams','visible_team_ids','visible_user_ids','archived'
        ]

    def create(self, validated_data):
        teams = validated_data.pop('visible_team_ids', [])
        users = validated_data.pop('visible_users', [])
        alert = Alert.objects.create(**validated_data)
        if teams:
            alert.visible_teams.set(teams)
        if users:
            alert.visible_users.set(users)
        return alert

    def update(self, instance, validated_data):
        teams = validated_data.pop('visible_team_ids', None)
        users = validated_data.pop('visible_users', None)
        for k,v in validated_data.items():
            setattr(instance, k, v)
        instance.save()
        if teams is not None:
            instance.visible_teams.set(teams)
        if users is not None:
            instance.visible_users.set(users)
        return instance

class NotificationDeliverySerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationDelivery
        fields = '__all__'

class UserAlertPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserAlertPreference
        fields = '__all__'
