from django.core.management.base import BaseCommand
from ...models import PetriNet, Place, Transition, Arc

class Command(BaseCommand):
    help = 'Initialize sample data for the Petri Net simulator'

    def handle(self, *args, **options):
        # Create a sample Petri Net
        net = PetriNet.objects.create(name='Зразок мережі Петрі')
        
        # Create places
        p1 = Place.objects.create(
            petri_net=net,
            name='Місце 1',
            tokens=1,
            x=100,
            y=100
        )
        
        p2 = Place.objects.create(
            petri_net=net,
            name='Місце 2',
            tokens=0,
            x=300,
            y=100
        )
        
        # Create transitions
        t1 = Transition.objects.create(
            petri_net=net,
            name='Перехід 1',
            x=200,
            y=100
        )
        
        # Create arcs
        Arc.objects.create(
            petri_net=net,
            source_id=p1.id,
            target_id=t1.id,
            weight=1,
            arc_type=Arc.ArcType.PLACE_TO_TRANSITION
        )
        
        Arc.objects.create(
            petri_net=net,
            source_id=t1.id,
            target_id=p2.id,
            weight=1,
            arc_type=Arc.ArcType.TRANSITION_TO_PLACE
        )
        
        self.stdout.write(self.style.SUCCESS(f'Successfully created sample Petri Net with ID: {net.id}'))
