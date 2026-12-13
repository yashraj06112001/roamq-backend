from offers.interfaces import IofferDescriptionRepository
from offers.models import OfferDescription
from offers.dtos import OfferResponseDto,GetOfferDto,CreateOfferDto,UpdateOfferDto,DeleteOfferDto,ResponseDeleteOfferDto
class OfferDescriptionRepository(IofferDescriptionRepository):
    def getAllOfferDescription(self)->list[OfferResponseDto]:
        alloffers=OfferDescription.objects.all()
        finalList:list[OfferResponseDto]=[]
        for data in alloffers:
            x=OfferResponseDto(
                        id=data.id,
                        offer_name=data.offer_name,
                        offer_caption=data.offer_caption,
                        offer_minimum_amount=data.offer_minimum_amount,
                        offer_description=data.offer_description,
                        terms_and_conditions=data.terms_and_conditions,
                        offer_coupon=data.offer_coupon,
                        offer_starting_date=data.offer_starting_date,
                        offer_ending_date=data.offer_ending_date,
                        offer_discount=data.offer_discount)
            finalList.append(x)
        return finalList
    def getOfferDescriptionById(self,dto:GetOfferDto)->OfferResponseDto:
         id=dto.id
         offer=OfferDescription.objects.filter(id=id).first()
         if offer is None:
            raise ValueError(f"OfferDescription with id={dto.id} not found")
         data=OfferResponseDto(id=offer.id,
                               offer_name=offer.offer_name,
                               offer_caption=offer.offer_caption,
                               offer_minimum_amount=offer.offer_minimum_amount,
                               offer_description=offer.offer_description,
                               terms_and_conditions=offer.terms_and_conditions,
                               offer_coupon=offer.offer_coupon,
                               offer_starting_date=offer.offer_starting_date,
                               offer_ending_date=offer.offer_ending_date,
                               offer_discount=offer.offer_discount,)
         return data
    def createOfferDescription(self,dto:CreateOfferDto)->OfferResponseDto:
        offer_name=dto.offer_name
        offer_caption=dto.offer_caption
        offer_minimum_amount=dto.offer_minimum_amount
        offer_description=dto.offer_description
        terms_and_conditions=dto.terms_and_conditions
        offer_coupon=dto.offer_coupon
        offer_starting_date=dto.offer_starting_date
        offer_ending_date=dto.offer_ending_date
        offer_discount=dto.offer_discount

        #create a new offerDescription
        try:
            data=OfferDescription(offer_name=offer_name,offer_caption=offer_caption,offer_minimum_amount=offer_minimum_amount,
                                          offer_description=offer_description,terms_and_conditions=terms_and_conditions,offer_coupon=offer_coupon,
                                          offer_starting_date=offer_starting_date,offer_ending_date=offer_ending_date,offer_discount=offer_discount)
            data.save()
        except Exception as err:
            raise err

        response= OfferResponseDto(id=data.id,
                                offer_name=data.offer_name,
                                offer_caption=data.offer_caption,
                                offer_minimum_amount=data.offer_minimum_amount,
                                offer_description=data.offer_description,
                                terms_and_conditions=data.terms_and_conditions,
                                offer_coupon=data.offer_coupon,
                                offer_starting_date=data.offer_starting_date,
                                offer_ending_date=data.offer_ending_date,
                                offer_discount=data.offer_discount)
        return response

    def updateOfferDescription(self,dto:UpdateOfferDto)->OfferResponseDto:
        try: 
            OfferDescription.objects.filter(dto.id).update(offer_name=dto.offer_name,offer_caption=dto.offer_caption, offer_minimum_amount=dto.offer_minimum_amount,
                                                                   offer_description=dto.offer_description,terms_and_conditions=dto.terms_and_conditions,
                                                                   offer_coupon=dto.offer_coupon,offer_starting_date=dto.offer_starting_date,offer_ending_date=dto.offer_ending_date,
                                                                   offer_discount=dto.offer_discount)
        except Exception as err:
            raise err

        response= OfferResponseDto(id=dto.id,
                                offer_name=dto.offer_name,
                                offer_caption=dto.offer_caption,
                                offer_minimum_amount=dto.offer_minimum_amount,
                                offer_description=dto.offer_description,
                                terms_and_conditions=dto.terms_and_conditions,
                                offer_coupon=dto.offer_coupon,
                                offer_starting_date=dto.offer_starting_date,
                                offer_ending_date=dto.offer_ending_date,
                                offer_discount=dto.offer_discount)
        return response

    def deleteOfferDescription(self,dto:DeleteOfferDto):
        try:
            offer = OfferDescription.objects.filter(id=dto.id).first()
            if offer is None:
                raise ValueError(f"OfferDescription with id={dto.id} not found")

            offer.delete()
        except Exception:
            raise

        return ResponseDeleteOfferDto(
            message=f"OfferDescription with id={dto.id} deleted successfully"
        )


        
        

        

        
        
      

    
    


