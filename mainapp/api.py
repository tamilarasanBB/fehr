from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from .models import MS_ServicePlan
from .serializers import MS_ServicePlanSerializer

def common_response(status_code, message=None):
    return {
        'status_code': status_code,
        'data': f"{message}",
    }

class RegisterServiceplan(APIView):
    def post(self, request, *args, **kwargs):
        try:
            # Deserialize the incoming data
            print('Request Data:', request.data)
            serializer = MS_ServicePlanSerializer(data=request.data)
            
            # Check if serializer is valid
            if serializer.is_valid():
                ms_id = serializer.validated_data["ms_id"]
                description = serializer.validated_data['description']
                
                # Check if a service plan with the same ms_id already exists
                ms_data = MS_ServicePlan.objects.filter(ms_id=ms_id).last()
                
                if ms_data:
                    # If a service plan exists with the same ms_id, check for the description
                    if ms_data.description == description:
                        return Response(
                            common_response(status_code=0, message='Already registered'),
                            status=status.HTTP_400_BAD_REQUEST
                        )
                    # If description is different, update the existing record
                    ms_data.description = description
                    ms_data.save()
                else:
                    # If no service plan exists, save the new one
                    serializer.save()
                
                return Response(data=serializer.data, status=status.HTTP_200_OK)
            else:
                print("Validation Errors:", serializer.errors)  # Debug line
                return Response(data=serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as error:
            # Handle and log the error
            print(f"Error: {error}")  # Replace with proper logging
            return Response(
                common_response(status_code=0, message=str(error)),
                status=status.HTTP_404_NOT_FOUND
            )
