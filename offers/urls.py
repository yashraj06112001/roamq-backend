from django.urls import path
from offers.views import OfferCreateAPIView, OfferListAPIView,OfferDetailAPIView,OfferUpdateAPIView,OfferDeleteAPIView
app_name="offers"

urlpatterns=[
    path("",OfferCreateAPIView.as_view(),name="create-offer"),
    path("/all/",OfferListAPIView.as_view(),name="all-offers"),
    path("<int:offer_id>/detail/", OfferDetailAPIView.as_view(), name="offer-detail"),
    path("<int:offer_id>/update/", OfferUpdateAPIView.as_view(), name="offer-update"),
    path("<int:offer_id>/delete/", OfferDeleteAPIView.as_view(), name="offer-delete"),
]