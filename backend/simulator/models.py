from django.db import models
import uuid
from typing import List, Dict, Set, Tuple, Optional
from collections import defaultdict

class PetriNet(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, default='Нова мережа Петрі')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = 'Мережа Петрі'
        verbose_name_plural = 'Мережі Петрі'
        
    def get_adjacency_matrix(self) -> Tuple[Dict, Dict, List[str]]:
        """Повертає матрицю суміжності та список ідентифікаторів місць."""
        places = {str(place.id): i for i, place in enumerate(self.places.all())}
        transitions = {str(trans.id): i for i, trans in enumerate(self.transitions.all())}
        
        # Ініціалізація матриць ваг
        n = len(places)
        m = len(transitions)
        
        # Матриця ваг від місць до переходів
        W_plus = [[0] * m for _ in range(n)]
        # Матриця ваг від переходів до місць
        W_minus = [[0] * m for _ in range(n)]
        
        # Заповнюємо матриці на основі дуг
        for arc in self.arcs.all():
            if arc.arc_type == 'pt':  # Місце -> Перехід
                if str(arc.source_id) in places and str(arc.target_id) in transitions:
                    i = places[str(arc.source_id)]
                    j = transitions[str(arc.target_id)]
                    W_plus[i][j] = arc.weight
            else:  # Перехід -> Місце
                if str(arc.source_id) in transitions and str(arc.target_id) in places:
                    j = transitions[str(arc.source_id)]
                    i = places[str(arc.target_id)]
                    W_minus[i][j] = arc.weight
        
        return W_plus, W_minus, list(places.keys())
    
    def get_marking(self) -> List[int]:
        """Повертає поточну розмітку мережі."""
        return [place.tokens for place in self.places.all().order_by('id')]
    
    def get_enabled_transitions(self) -> List[dict]:
        """Повертає список доступних переходів."""
        W_plus, W_minus, _ = self.get_adjacency_matrix()
        marking = self.get_marking()
        enabled = []
        
        for t_idx, transition in enumerate(self.transitions.all()):
            is_enabled = True
            for p_idx, tokens in enumerate(marking):
                if W_plus[p_idx][t_idx] > tokens:
                    is_enabled = False
                    break
            if is_enabled:
                enabled.append({
                    'id': str(transition.id),
                    'name': transition.name
                })
                
        return enabled
    
    def fire_transition(self, transition_id: str) -> bool:
        """Активує перехід за ідентифікатором."""
        W_plus, W_minus, place_ids = self.get_adjacency_matrix()
        marking = self.get_marking()
        
        # Знаходимо індекс переходу
        transition_idx = None
        for i, t in enumerate(self.transitions.all()):
            if str(t.id) == transition_id:
                transition_idx = i
                break
                
        if transition_idx is None:
            return False
            
        # Перевіряємо, чи перехід доступний
        for p_idx, tokens in enumerate(marking):
            if W_plus[p_idx][transition_idx] > tokens:
                return False
                
        # Виконуємо перехід
        for p_idx in range(len(marking)):
            # Видаляємо маркери з вхідних місць
            marking[p_idx] -= W_plus[p_idx][transition_idx]
            # Додаємо маркери у вихідні місця
            marking[p_idx] += W_minus[p_idx][transition_idx]
            
        # Оновлюємо кількість маркерів у БД
        for i, place_id in enumerate(place_ids):
            place = self.places.get(id=place_id)
            place.tokens = marking[i]
            place.save()
            
        return True
    
    def check_deadlock(self) -> bool:
        """Перевіряє, чи є у мережі тупикова ситуація."""
        return len(self.get_enabled_transitions()) == 0
    
    def build_reachability_tree(self, max_depth: int = 10) -> dict:
        """Побудова дерева досяжності."""
        visited = set()
        tree = {}
        initial_marking = tuple(self.get_marking())
        
        def dfs(marking, depth=0):
            if depth > max_depth:
                return None
                
            marking_key = tuple(marking)
            if marking_key in visited:
                return marking_key
                
            visited.add(marking_key)
            node = {
                'marking': marking,
                'children': {}
            }
            
            # Зберігаємо поточну розмітку
            current_marking = self.get_marking()
            
            # Перевіряємо всі можливі переходи
            for transition in self.transitions.all():
                # Встановлюємо поточну розмітку
                for i, place in enumerate(self.places.all().order_by('id')):
                    place.tokens = marking[i]
                    place.save()
                
                # Спробуємо активувати перехід
                if self.fire_transition(str(transition.id)):
                    new_marking = tuple(self.get_marking())
                    child_key = dfs(new_marking, depth + 1)
                    node['children'][str(transition.id)] = child_key
                    
            # Відновлюємо початкову розмітку
            for i, place in enumerate(self.places.all().order_by('id')):
                place.tokens = current_marking[i]
                place.save()
                
            tree[marking_key] = node
            return marking_key
            
        dfs(initial_marking)
        return tree


class Place(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    petri_net = models.ForeignKey(PetriNet, on_delete=models.CASCADE, related_name='places')
    name = models.CharField(max_length=100, default='Місце')
    tokens = models.PositiveIntegerField(default=0)
    x = models.FloatField(default=0)
    y = models.FloatField(default=0)
    
    def __str__(self):
        return f"{self.name} ({self.tokens})"


class Transition(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    petri_net = models.ForeignKey(PetriNet, on_delete=models.CASCADE, related_name='transitions')
    name = models.CharField(max_length=100, default='Перехід')
    x = models.FloatField(default=0)
    y = models.FloatField(default=0)
    
    def __str__(self):
        return self.name


class Arc(models.Model):
    class ArcType(models.TextChoices):
        PLACE_TO_TRANSITION = 'pt', 'Місце до переходу'
        TRANSITION_TO_PLACE = 'tp', 'Перехід до місця'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    petri_net = models.ForeignKey(PetriNet, on_delete=models.CASCADE, related_name='arcs')
    source_id = models.UUIDField()
    target_id = models.UUIDField()
    weight = models.PositiveIntegerField(default=1)
    arc_type = models.CharField(max_length=2, choices=ArcType.choices)
    
    def __str__(self):
        return f"{self.get_arc_type_display()} ({self.weight})"
