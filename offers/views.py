from django.shortcuts import render
from rest_framework import status
from rest_framework.views import APIView
from offers.dependencies import get_offer_services
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from offers.serializers import OfferDescriptionCreateSerializer,OfferDescriptionResponseSerializer,OfferDescriptionUpdateSerializer
from offers.interfaces import IofferDescriptionService
from offers.dtos import DeleteOfferDto,CreateOfferDto,GetOfferDto,UpdateOfferDto
# Create your views here.
class BaseOfferAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def getService(self)->IofferDescriptionService:
        return get_offer_services()

#create the view for creation of the offer
class OfferCreateAPIView(BaseOfferAPIView):
    def post(self,request:Request)->Response:
        service=self.getService()
        user_data=request.data
        serial=OfferDescriptionCreateSerializer(data=user_data)
        #to handle if it is not valid
        if not serial.is_valid():
            first_field, first_errors = next(iter(serial.errors.items()))
            main_reason = (
            str(first_errors[0])
            if isinstance(first_errors, (list, tuple)) and first_errors
            else str(first_errors)
            )

            return Response(
            {
                "success": False,
                "message": f"Offer creation failed: {main_reason}",
                "reason": main_reason,
                "field": first_field,
                "errors": serial.errors,  # saare fields ke details bhi saath mein rakh sakte ho
            },
            status=status.HTTP_400_BAD_REQUEST,
            )
        dto:CreateOfferDto=serial.to_dto()
        try:
            serviceResponse=service.createOfferDescriptionService(dto)
            funcRes=OfferDescriptionResponseSerializer(serviceResponse)
            return Response(funcRes.data, status=status.HTTP_201_CREATED)
        except Exception as exc:
            stat=status.HTTP_500_INTERNAL_SERVER_ERROR
            return Response(
                {
                "error":"Internal server error",
                "status":stat
                },status=stat)

class OfferListAPIView(BaseOfferAPIView):
    def get(self,request:Request)->Response:
        try:
            service=self.getService()
            data=service.getAllOfferDescriptionService()
            funcRes=OfferDescriptionResponseSerializer(data,many=True)
            return Response(funcRes.data,status=status.HTTP_200_OK)
        except Exception as err:
            stat=status.HTTP_500_INTERNAL_SERVER_ERROR
            return Response({
                "error":"Internal server error",
                "status":stat
            },status=stat)

class OfferDetailAPIView(BaseOfferAPIView):
    def get(self,request:Request)->Response:
        id=request.query_params.get("id")
        #service has to be called for this to handle the details
        service=self.getService()

        try:
            id:GetOfferDto=id
            data=service.getOfferDescriptionByIdService(id)
            funcRes=OfferDescriptionResponseSerializer(data)
            return Response(funcRes.data,status=status.HTTP_200_OK)
        except Exception as err:
                    stat=status.HTTP_500_INTERNAL_SERVER_ERROR
                    return Response({
                        "error":"Internal server error",
                        "status":stat
                    },status=stat)
        

class OfferUpdateAPIView(BaseOfferAPIView):
     def put(self, request:Request)->Response:
          offerData=request.data
          serial=OfferDescriptionUpdateSerializer(offerData)
          if not serial.is_valid():
                      first_field, first_errors = next(iter(serial.errors.items()))
                      main_reason = (
                      str(first_errors[0])
                      if isinstance(first_errors, (list, tuple)) and first_errors
                      else str(first_errors)
                      )
          
                      return Response(
                      {
                          "success": False,
                          "message": f"Offer creation failed: {main_reason}",
                          "reason": main_reason,
                          "field": first_field,
                          "errors": serial.errors,  # saare fields ke details bhi saath mein rakh sakte ho
                      },
                      status=status.HTTP_400_BAD_REQUEST,
                      )
          dto:UpdateOfferDto=serial.to_dto()
          service=self.getService()
          try:
               data=service.updateOfferDescriptionService(dto)
               funcRes=OfferDescriptionResponseSerializer(data)
               return Response(funcRes.data,status=status.HTTP_200_OK)
          except Exception as err:
            stat=status.HTTP_500_INTERNAL_SERVER_ERROR
            return Response({
                            "error":"Internal server error",
                            "status":stat},
                            status=stat)
               

class OfferDeleteAPIView(BaseOfferAPIView):
    def delete(self, request: Request) -> Response:
        offer_id = request.query_params.get("id")
        if not offer_id:
            return Response(
                {
                    "success": False,
                    "error": "Query parameter 'id' is required",
                    "status": status.HTTP_400_BAD_REQUEST,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            service = self.getService()
            dto = DeleteOfferDto(id=int(offer_id))
            data = service.deleteOfferDescriptionService(dto)

            return Response(
                {
                    "success": True,
                    "message": data.message,
                },
                status=status.HTTP_200_OK,
            )
        except ValueError as err:
            return Response(
                {
                    "success": False,
                    "error": str(err),
                    "status": status.HTTP_400_BAD_REQUEST,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as err:
            stat = status.HTTP_500_INTERNAL_SERVER_ERROR
            return Response(
                {
                    "error": "Internal server error",
                    "status": stat,
                },
                status=stat,
            )
        
        
        



