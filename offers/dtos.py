from dataclasses import dataclass
from datetime import date
from typing import Optional

#request Dtos
@dataclass(frozen=True)
class CreateOfferDto:
    offer_name:str
    offer_caption:str
    offer_minimum_amount:int
    offer_description:str
    terms_and_conditions:int
    offer_coupon:str
    offer_starting_date:date
    offer_ending_date:date
    offer_discount:int=0

@dataclass(frozen=True)
class UpdateOfferDto:
    id:int
    offer_name:str
    offer_caption:str
    offer_minimum_amount:int
    offer_description:str
    terms_and_conditions:int
    offer_coupon:str
    offer_starting_date:date
    offer_ending_date:date
    offer_discount:int

@dataclass(frozen=True)
class DeleteOfferDto:
    id:int

@dataclass(frozen=True)
class GetOfferDto:
    id:int

#response Dtos
@dataclass(frozen=True)
class ResponseDeleteOfferDto:
    message:str

@dataclass(frozen=True)
class OfferResponseDto:
    id:int
    offer_name:str
    offer_caption:str
    offer_minimum_amount:int
    offer_description:str
    terms_and_conditions:int
    offer_coupon:str
    offer_starting_date:date
    offer_ending_date:date
    offer_discount:int