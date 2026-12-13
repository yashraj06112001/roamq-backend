
from offers.interfaces import IofferDescriptionService
from offers.dtos import OfferResponseDto,GetOfferDto,CreateOfferDto,UpdateOfferDto,DeleteOfferDto,ResponseDeleteOfferDto
from offers.interfaces import IofferDescriptionRepository
class OfferDescriptionServices(IofferDescriptionService):
    def __init__(self,repository:IofferDescriptionRepository):
        self.repository=repository
        
    def getAllOfferDescriptionService(self)->list[OfferResponseDto]:
        data=self.repository.getAllOfferDescription()
        return data
    def getOfferDescriptionByIdService(self,dto:GetOfferDto)->OfferResponseDto:
        data=self.repository.getOfferDescriptionById(dto)
        return data
    def createOfferDescriptionService(self,dto:CreateOfferDto)->OfferResponseDto:
        data=self.repository.createOfferDescription(dto)
        return data
    def updateOfferDescriptionService(self,dto:UpdateOfferDto)->OfferResponseDto:
        data=self.repository.updateOfferDescription(dto)
        return data
    def deleteOfferDescriptionService(self,dto:DeleteOfferDto)->ResponseDeleteOfferDto:
        data=self.repository.deleteOfferDescription(dto)
        return data

