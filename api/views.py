from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes

from api.serializers import *
from api.models import *



# Create your views here.
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def apiAvailable(request, id):
    product = get_object_or_404(Product, id=id)

    product.is_availaible = not product.is_availaible
    product.save()

    return Response({'detail': "Product availability updated successfully."}, status=status.HTTP_200_OK)


class ApiCategory(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, id):
        return get_object_or_404(Category, id=id)
    
    def get(self, request, id=None):
        if id:
            category = self.get_object(id)
            serializer = CategorySerializer(category)
            return Response({'data': serializer.data}, status=status.HTTP_200_OK)
        
        categories = Category.objects.all()
        serializers = CategorySerializer(categories, many=True)
        return Response({'data': serializers.data}, status=status.HTTP_200_OK)
    
    def post(self, request):
        fields = ['name', 'desc']
        category_data = {field: request.data.get(field) for field in fields}

        icon = request.FILES.get('icon')
        if icon:
            category_data['icon'] = icon

        try:
            category = Category.objects.create(**category_data)

            serializer = CategorySerializer(category)
            return Response({'data': serializer.data}, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    def put(self, request, id):
        category = get_object_or_404(Category, id=id)

        fields = ['name', 'desc']
        
        category_data = {}
        for field in fields:
            category_data[field] = request.data.get(field)

        icon = request.FILES.get('icon')
        if icon:
            category_data['icon'] = icon

        try:
            with transaction.atomic():
                for field, value in category_data.items():
                    if value is not None:
                        setattr(category, field, value)

                category.save()

            serializer = CategorySerializer(category)
            return Response({'data': serializer.data}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, id):
        category = get_object_or_404(Category, id=id)
        category.delete()
        return Response({'detail': "Category successfully deleted."}, status=status.HTTP_200_OK)

    
class ApiProduct(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, id):
        return get_object_or_404(Product, id=id)
    
    def get(self, request, id=None):
        if id:
            product = self.get_object(id)
            images = ImageProduct.objects.filter(product=product)
            serializer = ProductSerializer(product)
            serializerImage = ImageProductSerializer(images, many=True)
            return Response({'data': serializer.data, 'images': serializerImage.data}, status=status.HTTP_200_OK)
        
        products = Product.objects.all().order_by("-updated")
        serializers = ProductSerializer(products, many=True)
        return Response({'data': serializers.data}, status=status.HTTP_200_OK)
    
    def post(self, request):
        fields = ['name', 'description', 'price', 'quantity', 'is_availaible', 'conditions', 'category']
        
        product_data = {}
        for field in fields:
            product_data[field] = request.data.get(field)
        
        category_id = product_data.get('category')
        category = get_object_or_404(Category, id=category_id)
        product_data['category'] = category
        
        thumbnail = request.FILES.get('thumbnail')
        if thumbnail:
            product_data['thumbnail'] = thumbnail
        
        try:
            with transaction.atomic():
                product = Product.objects.create(**product_data)
                
                images = request.FILES.getlist('images')
                for image_file in images:
                    ImageProduct.objects.create(product=product, images=image_file)
        
                serializer = ProductSerializer(product)
                return Response({'data': serializer.data}, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    def put(self, request, id):
        product = get_object_or_404(Product, id=id)

        fields = ['name', 'description', 'price', 'quantity', 'is_availaible', 'conditions']
        
        product_data = {}
        for field in fields:
            product_data[field] = request.data.get(field)

        category_id = request.data.get('category')
        if category_id:
            category = get_object_or_404(Category, id=category_id)
            product_data['category'] = category
        
        thumbnail = request.FILES.get('thumbnail')
        if thumbnail:
            product_data['thumbnail'] = thumbnail
        
        try:
            with transaction.atomic():
                for field, value in product_data.items():
                    if value is not None:
                        setattr(product, field, value)

                product.save()

                images = request.FILES.getlist('images')
                if images:
                    product.images.all().delete()

                    image_instances = [ImageProduct(product=product, images=image_file) for image_file in images]
                    ImageProduct.objects.bulk_create(image_instances)

            serializer = ProductSerializer(product)
            return Response({'data': serializer.data}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, id):
        product = get_object_or_404(Product, id=id)
        product.delete()
        return Response({'detail': "Product deleted successfully."}, status=status.HTTP_200_OK)
    

