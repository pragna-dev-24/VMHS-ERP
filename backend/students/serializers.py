from rest_framework import serializers
from .models import Student, Attendance, Fee


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = '__all__'


class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(
        source='student.name',
        read_only=True
    )

    class Meta:
        model = Attendance
        fields = '__all__'


class FeeSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(
        source='student.name',
        read_only=True
    )
    balance = serializers.ReadOnlyField()

    class Meta:
        model = Fee
        fields = '__all__'

    def validate(self, data):
        total = data.get(
            'total_amount',
            getattr(self.instance, 'total_amount', 0)
        )
        paid = data.get(
            'paid_amount',
            getattr(self.instance, 'paid_amount', 0)
        )

        if total < 0 or paid < 0 or paid > total:
            raise serializers.ValidationError(
                "Payment must be between zero and total fees."
            )

        return data