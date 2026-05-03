"""
Management command to recalculate storage usage for all businesses
Run after adding storage_used_bytes field: python manage.py recalculate_storage
"""
from django.core.management.base import BaseCommand
from apps.business.models import Business
from apps.core.storage_utils import StorageConverter


class Command(BaseCommand):
    help = 'Recalculate storage usage for all businesses'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--business-id',
            type=int,
            help='Recalculate for specific business ID only',
        )
    
    def handle(self, *args, **options):
        business_id = options.get('business_id')
        
        if business_id:
            businesses = Business.objects.filter(id=business_id)
            if not businesses.exists():
                self.stdout.write(self.style.ERROR(f'Business with ID {business_id} not found'))
                return
        else:
            businesses = Business.objects.all()
        
        total = businesses.count()
        self.stdout.write(f'Recalculating storage for {total} business(es)...')
        
        for i, business in enumerate(businesses, 1):
            old_value = business.storage_used_bytes
            new_value = business.update_storage_usage()
            
            old_mb = StorageConverter.bytes_to_mb(old_value)
            new_mb = StorageConverter.bytes_to_mb(new_value)
            
            self.stdout.write(
                f'[{i}/{total}] {business.name}: '
                f'{old_mb:.2f} MB -> {new_mb:.2f} MB'
            )
        
        self.stdout.write(self.style.SUCCESS(f'✓ Successfully recalculated storage for {total} business(es)'))
