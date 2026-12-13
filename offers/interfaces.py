from abc import ABC, abstractmethod
from offers.dtos import CreateOfferDto,UpdateOfferDto,DeleteOfferDto,GetOfferDto,ResponseDeleteOfferDto,OfferResponseDto

class IofferDescriptionRepository(ABC):
    @abstractmethod
    def getAllOfferDescription(self)->list[OfferResponseDto]:
        '''this is to return all the offers from the repository'''
    @abstractmethod
    def getOfferDescriptionById(self,dto:GetOfferDto)->OfferResponseDto:
        '''this will return the offerbased on its Id'''
    @abstractmethod
    def createOfferDescription(self,dto:CreateOfferDto)->OfferResponseDto:
        '''this is basically creating an offer and returning it'''
    @abstractmethod
    def updateOfferDescription(self,dto:UpdateOfferDto)->OfferResponseDto:
        '''this is for updating the offer atlast to make it correct'''
    @abstractmethod
    def deleteOfferDescription(self,dto:DeleteOfferDto)->ResponseDeleteOfferDto:
        '''this is for deleting the offer and return delete response'''

class IofferDescriptionService(ABC):
    @abstractmethod
    def getAllOfferDescriptionService(self)->list[OfferResponseDto]:
        '''this is the service call for getting all the description'''
    @abstractmethod
    def getOfferDescriptionByIdService(self,dto:GetOfferDto)->OfferResponseDto:
        '''this service will give me the description of an particular offer based on its Id'''
    @abstractmethod
    def createOfferDescriptionService(self,dto:CreateOfferDto)->OfferResponseDto:
         '''this is basically creating an offer and returning it'''
    @abstractmethod
    def updateOfferDescriptionService(self,dto:UpdateOfferDto)->OfferResponseDto:
         '''this is for updating the offer atlast to make it correct'''
    @abstractmethod
    def deleteOfferDescriptionService(self,dto:DeleteOfferDto)->ResponseDeleteOfferDto:
         '''this is for deleting the offer and return delete response'''  
