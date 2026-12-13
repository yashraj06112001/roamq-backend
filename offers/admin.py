from django.contrib import admin
from offers.models import OfferDescription

# Register your models here.
@admin.register(OfferDescription)
class OfferDescriptionAdmin(admin.ModelAdmin):
    list_display=(
        "id",
        "offer_name",
        "offer_discount",
        "offer_minimum_amount",
        "offer_description",
        "terms_and_conditions",
        "offer_coupon",
        "offer_starting_date",
        "offer_ending_date",
    )

    list_filter=("offer_starting_date","offer_minimum_amount")
    search_fields=("offer_name","offer_coupon")
