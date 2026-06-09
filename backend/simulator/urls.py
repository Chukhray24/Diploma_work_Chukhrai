from django.urls import path, include
from rest_framework_nested import routers
from . import views

router = routers.DefaultRouter()
router.register(r'petri-nets', views.PetriNetViewSet, basename='petri-net')

# Nested routers for related resources
petri_net_router = routers.NestedSimpleRouter(router, r'petri-nets', lookup='petri_net')
petri_net_router.register(r'places', views.PlaceViewSet, basename='place')
petri_net_router.register(r'transitions', views.TransitionViewSet, basename='transition')
petri_net_router.register(r'arcs', views.ArcViewSet, basename='arc')

# Additional API endpoints for simulation and analysis
petri_net_router.register(
    r'simulate', 
    views.PetriNetViewSet, 
    basename='petri-net-simulate'
)

urlpatterns = [
    path('', include(router.urls)),
    path('', include(petri_net_router.urls)),
    
    # Simulation endpoints
    path(
        'petri-nets/<uuid:pk>/enabled-transitions/',
        views.PetriNetViewSet.as_view({'get': 'enabled_transitions'}),
        name='petri-net-enabled-transitions'
    ),
    path(
        'petri-nets/<uuid:pk>/check-deadlock/',
        views.PetriNetViewSet.as_view({'get': 'check_deadlock'}),
        name='petri-net-check-deadlock'
    ),
    path(
        'petri-nets/<uuid:pk>/reachability-tree/',
        views.PetriNetViewSet.as_view({'get': 'reachability_tree'}),
        name='petri-net-reachability-tree'
    ),
    path(
        'petri-nets/<uuid:pk>/reset/',
        views.PetriNetViewSet.as_view({'post': 'reset'}),
        name='petri-net-reset'
    ),
]
