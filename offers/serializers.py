from rest_framework import serializers
from offers.models import OfferDescription
from offers.dtos import CreateOfferDto,UpdateOfferDto
class OfferDescriptionResponseSerializer(serializers.ModelSerializer):
    '''read-only serializer for exposing offer description'''

    class Meta:
        model=OfferDescription
        fields=[
            "offer_name",
            "offer_discount",
            "offer_caption",
            "offer_minimum_amount",
            "offer_description",
            "terms_and_conditions",
            "offer_coupon",
            "offer_starting_date",
            "offer_ending_date",
            "created_at",
            "updated_at"
        ]
        read_only_fields = fields

class OfferDescriptionCreateSerializer(serializers.Serializer):
    ''' converting the payload into dto for create'''
    offer_name=serializers.CharField(max_length=255)
    offer_discount = serializers.IntegerField(min_value=0, default=0)
    offer_caption = serializers.CharField()
    offer_minimum_amount = serializers.IntegerField(min_value=0)
    offer_description = serializers.CharField()
    terms_and_conditions = serializers.IntegerField(min_value=0)
    offer_coupon = serializers.CharField(max_length=20)
    offer_starting_date = serializers.DateField()
    offer_ending_date = serializers.DateField()

    def to_dto(self)->CreateOfferDto:
        return CreateOfferDto(**self.validated_data)

class OfferDescriptionUpdateSerializer(serializers.Serializer):
    '''convert the payload into dto for update'''
    id=serializers.IntegerField()
    offer_name=serializers.CharField(max_length=255)
    offer_caption=serializers.CharField()
    offer_minimum_amount=serializers.IntegerField(min_value=0)
    offer_description=serializers.CharField()
    terms_and_conditions=serializers.IntegerField(min_value=0)
    offer_coupon=serializers.CharField(max_length=20)
    offer_starting_date=serializers.DateField()
    offer_ending_date=serializers.DateField()
    offer_discount=serializers.IntegerField(min_value=0, default=0)

    def to_dto(self)->UpdateOfferDto:
        return UpdateOfferDto(**self.validated_data)
    

