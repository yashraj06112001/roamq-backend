from django.db import models

# Create your models here.
class OfferDescription(models.Model):
    offer_name=models.CharField(max_length=255)
    offer_discount=models.PositiveIntegerField(default=0)
    offer_caption=models.TextField()
    offer_minimum_amount=models.PositiveBigIntegerField()
    offer_description=models.TextField()
    terms_and_conditions=models.PositiveBigIntegerField()
    offer_coupon=models.CharField(max_length=20)
    offer_starting_date=models.DateField()
    offer_ending_date=models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.offer_name
    
    

