from rest_framework.routers import DefaultRouter
from .views import CustomerViewSet, InvoiceViewSet

router = DefaultRouter()

router.register('customers', CustomerViewSet)
router.register('invoices', InvoiceViewSet)

urlpatterns = router.urls

