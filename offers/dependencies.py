from offers.repository import OfferDescriptionRepository
from offers.services import OfferDescriptionServices
from offers.interfaces import IofferDescriptionRepository, IofferDescriptionService

def get_offer_repository()->IofferDescriptionRepository:
    return OfferDescriptionRepository()

def get_offer_services()->IofferDescriptionService:
    return OfferDescriptionServices(repository=get_offer_repository())
