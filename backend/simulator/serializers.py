from rest_framework import serializers
from typing import Dict, List, Any, Optional
from .models import PetriNet, Place, Transition, Arc

class PlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = ['id', 'name', 'tokens', 'x', 'y']

class TransitionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transition
        fields = ['id', 'name', 'x', 'y']

class ArcSerializer(serializers.ModelSerializer):
    class Meta:
        model = Arc
        fields = ['id', 'source_id', 'target_id', 'weight', 'arc_type']

class PetriNetSerializer(serializers.ModelSerializer):
    places = PlaceSerializer(many=True, read_only=True)
    transitions = TransitionSerializer(many=True, read_only=True)
    arcs = ArcSerializer(many=True, read_only=True)
    
    class Meta:
        model = PetriNet
        fields = ['id', 'name', 'created_at', 'updated_at', 'places', 'transitions', 'arcs']

class PetriNetSimulationSerializer(serializers.Serializer):
    """
    Серіалізатор для симуляції мережі Петрі.
    """
    transition_id = serializers.UUIDField(required=False)
    initial_marking = serializers.DictField(
        child=serializers.IntegerField(min_value=0),
        required=False
    )

    def validate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Валідація даних для симуляції.
        
        Args:
            data: Вхідні дані для валідації
            
        Returns:
            Валідовані дані
        """
        return data


class EnabledTransitionsSerializer(serializers.Serializer):
    """
    Серіалізатор для списку доступних переходів.
    """
    id = serializers.UUIDField()
    name = serializers.CharField()


class DeadlockCheckSerializer(serializers.Serializer):
    """
    Серіалізатор для перевірки на тупикову ситуацію.
    """
    is_deadlock = serializers.BooleanField()


class ReachabilityTreeNodeSerializer(serializers.Serializer):
    """
    Серіалізатор для вузла дерева досяжності.
    """
    marking = serializers.ListField(child=serializers.IntegerField())
    children = serializers.DictField(
        child=serializers.CharField(),
        allow_empty=True
    )


class ReachabilityTreeSerializer(serializers.Serializer):
    """
    Серіалізатор для дерева досяжності.
    """
    tree = serializers.DictField(
        child=ReachabilityTreeNodeSerializer(),
        allow_empty=True
    )


class ResetSerializer(serializers.Serializer):
    """
    Серіалізатор для скидання стану мережі.
    """
    initial_marking = serializers.DictField(
        child=serializers.IntegerField(min_value=0),
        required=False
    )
