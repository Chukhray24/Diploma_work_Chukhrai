from rest_framework import viewsets, status, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.db import transaction
from typing import Dict, Any, List, Tuple
from .models import PetriNet, Place, Transition, Arc
from .serializers import (
    PetriNetSerializer, PlaceSerializer, TransitionSerializer, ArcSerializer,
    PetriNetSimulationSerializer, EnabledTransitionsSerializer,
    DeadlockCheckSerializer, ReachabilityTreeSerializer, ResetSerializer
)

class PetriNetViewSet(viewsets.ModelViewSet):
    queryset = PetriNet.objects.all()
    serializer_class = PetriNetSerializer
    
    def get_queryset(self):
        # In a real app, you would filter by the current user
        return PetriNet.objects.all().prefetch_related('places', 'transitions', 'arcs')
    
    @action(detail=True, methods=['post'])
    def simulate(self, request, pk=None):
        """Симуляція роботи мережі Петрі.
        
        Параметри:
        - transition_id: ID переходу для активації (опційно)
        
        Повертає:
        - enabled_transitions: список доступних переходів
        - petri_net: оновлений стан мережі
        """
        petri_net = self.get_object()
        serializer = PetriNetSimulationSerializer(data=request.data)
        
        if serializer.is_valid():
            # Отримуємо список доступних переходів
            enabled_transitions = petri_net.get_enabled_transitions()
            
            # Якщо вказано ID переходу, намагаємося його активувати
            transition_id = request.data.get('transition_id')
            if transition_id:
                # Перевіряємо, чи доступний цей перехід
                transition_enabled = any(t['id'] == transition_id for t in enabled_transitions)
                if not transition_enabled:
                    return Response(
                        {'error': 'Перехід не доступний для активації'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Активуємо перехід
                if not petri_net.fire_transition(transition_id):
                    return Response(
                        {'error': 'Не вдалося активувати перехід'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Оновлюємо список доступних переходів після активації
                enabled_transitions = petri_net.get_enabled_transitions()
            
            # Оновлюємо об'єкт мережі з БД
            petri_net.refresh_from_db()
            
            # Повертаємо результат
            return Response({
                'enabled_transitions': enabled_transitions,
                'petri_net': PetriNetSerializer(petri_net).data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def enabled_transitions(self, request, pk=None):
        """
        Отримання списку доступних переходів.
        
        Повертає список переходів, які можуть бути активовані в поточному стані мережі.
        """
        petri_net = self.get_object()
        enabled_transitions = petri_net.get_enabled_transitions()
        
        # Валідація даних через серіалізатор
        serializer = EnabledTransitionsSerializer(
            enabled_transitions,
            many=True,
            context={'request': request}
        )
        
        return Response({
            'enabled_transitions': serializer.data
        })
    
    @action(detail=True, methods=['get'])
    def check_deadlock(self, request, pk=None):
        """
        Перевірка на наявність тупикової ситуації.
        
        Повертає True, якщо у мережі настав тупік (немає доступних переходів).
        """
        petri_net = self.get_object()
        is_deadlock = petri_net.check_deadlock()
        
        # Валідація даних через серіалізатор
        serializer = DeadlockCheckSerializer({
            'is_deadlock': is_deadlock
        })
        
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def reachability_tree(self, request, pk=None):
        """
        Побудова дерева досяжності.
        
        Параметри:
        - max_depth: максимальна глибина дерева (за замовчуванням 10)
        
        Повертає дерево досяжності для поточної розмітки мережі.
        """
        petri_net = self.get_object()
        
        try:
            max_depth = int(request.query_params.get('max_depth', 10))
            if max_depth < 1 or max_depth > 50:
                raise ValidationError("Глибина повинна бути між 1 та 50")
                
            # Будуємо дерево досяжності
            tree = petri_net.build_reachability_tree(max_depth)
            
            # Валідація даних через серіалізатор
            serializer = ReachabilityTreeSerializer({
                'tree': tree
            })
            
            return Response(serializer.data)
            
        except ValueError as e:
            raise ValidationError("Невірний формат параметрів запиту") from e
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'])
    def reset(self, request, pk=None):
        """
        Скидання стану мережі до початкового.
        
        Параметри тіла запиту (необов'язкові):
        - initial_marking: словник {place_id: кількість_маркерів} для встановлення початкової розмітки
        
        Повертає оновлений стан мережі після скидання.
        """
        petri_net = self.get_object()
        
        # Валідація вхідних даних
        serializer = ResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Отримуємо початкову розмітку з валідованих даних
        initial_marking = serializer.validated_data.get('initial_marking', {})
        
        try:
            # Виконуємо оновлення в транзакції для уникнення часткового оновлення
            with transaction.atomic():
                # Скидаємо кількість маркерів у всіх місцях до 0
                petri_net.places.all().update(tokens=0)
                
                # Встановлюємо початкову розмітку з запиту, якщо вона вказана
                for place_id, tokens in initial_marking.items():
                    try:
                        place = petri_net.places.get(id=place_id)
                        place.tokens = tokens
                        place.save()
                    except (Place.DoesNotExist, ValueError) as e:
                        raise ValidationError(
                            f"Невірний ідентифікатор місця або кількість маркерів: {place_id}"
                        ) from e
            
            # Оновлюємо об'єкт з БД
            petri_net.refresh_from_db()
            
            # Повертаємо оновлений стан мережі
            return Response({
                'status': 'Мережу скинуто до початкового стану',
                'petri_net': PetriNetSerializer(petri_net).data
            })
            
        except Exception as e:
            return Response(
                {'error': f"Помилка під час скидання стану: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class PlaceViewSet(viewsets.ModelViewSet):
    serializer_class = PlaceSerializer
    
    def get_queryset(self):
        return Place.objects.filter(petri_net_id=self.kwargs['petri_net_pk'])
    
    def perform_create(self, serializer):
        petri_net = get_object_or_404(PetriNet, pk=self.kwargs['petri_net_pk'])
        serializer.save(petri_net=petri_net)


class TransitionViewSet(viewsets.ModelViewSet):
    serializer_class = TransitionSerializer
    
    def get_queryset(self):
        return Transition.objects.filter(petri_net_id=self.kwargs['petri_net_pk'])
    
    def perform_create(self, serializer):
        petri_net = get_object_or_404(PetriNet, pk=self.kwargs['petri_net_pk'])
        serializer.save(petri_net=petri_net)

class ArcViewSet(viewsets.ModelViewSet):
    serializer_class = ArcSerializer
    
    def get_queryset(self):
        return Arc.objects.filter(petri_net_id=self.kwargs['petri_net_pk'])
    
    def perform_create(self, serializer):
        petri_net = get_object_or_404(PetriNet, pk=self.kwargs['petri_net_pk'])
        serializer.save(petri_net=petri_net)
