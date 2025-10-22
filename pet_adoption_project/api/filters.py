# api/filters.py
import django_filters
from .models import PetPosting

class PetPostingFilter(django_filters.FilterSet):
    # Bộ lọc theo Tên (tìm kiếm chứa ký tự, không phân biệt hoa thường)
    pet_name = django_filters.CharFilter(lookup_expr='icontains')

    # Bộ lọc theo Loại (chính xác, không phân biệt hoa thường)
    pet_type = django_filters.CharFilter(lookup_expr='iexact')

    # Bộ lọc theo Giới tính (chính xác)
    gender = django_filters.ChoiceFilter(choices=PetPosting.GENDER_CHOICES)

    # Bộ lọc theo Tuổi (lớn hơn hoặc bằng)
    min_age = django_filters.NumberFilter(field_name='age', lookup_expr='gte')

    # Bộ lọc theo Tuổi (nhỏ hơn hoặc bằng)
    max_age = django_filters.NumberFilter(field_name='age', lookup_expr='lte')

    class Meta:
        model = PetPosting
        # Liệt kê các trường bạn muốn lọc trực tiếp (chính xác)
        # Bao gồm cả các trường được định nghĩa ở trên (pet_name, age)
        fields = ['pet_type', 'gender', 'pet_name', 'age']