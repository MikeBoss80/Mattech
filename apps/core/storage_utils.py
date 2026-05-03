"""
Storage Utilities

Centralized utilities for storage calculations and conversions
to avoid code duplication and magic numbers.
"""
from decimal import Decimal
from typing import Union
from apps.core.constants import StorageUnits


class StorageConverter:
    """
    Utility class for storage unit conversions.
    
    All methods are static to avoid instantiation overhead
    and follow functional programming principles.
    """
    
    @staticmethod
    def bytes_to_kb(bytes_value: int, precision: int = 2) -> float:
        """
        Convert bytes to kilobytes.
        
        Args:
            bytes_value: Size in bytes
            precision: Decimal precision for rounding
            
        Returns:
            Size in kilobytes
        """
        if bytes_value < 0:
            return 0.0
        return round(bytes_value / StorageUnits.BYTES_PER_KB, precision)
    
    @staticmethod
    def bytes_to_mb(bytes_value: int, precision: int = 2) -> float:
        """
        Convert bytes to megabytes.
        
        Args:
            bytes_value: Size in bytes
            precision: Decimal precision for rounding
            
        Returns:
            Size in megabytes
        """
        if bytes_value < 0:
            return 0.0
        return round(bytes_value / StorageUnits.BYTES_PER_MB, precision)
    
    @staticmethod
    def bytes_to_gb(bytes_value: int, precision: int = 2) -> float:
        """
        Convert bytes to gigabytes.
        
        Args:
            bytes_value: Size in bytes
            precision: Decimal precision for rounding
            
        Returns:
            Size in gigabytes
        """
        if bytes_value < 0:
            return 0.0
        return round(bytes_value / StorageUnits.BYTES_PER_GB, precision)
    
    @staticmethod
    def mb_to_bytes(mb_value: Union[int, float]) -> int:
        """
        Convert megabytes to bytes.
        
        Args:
            mb_value: Size in megabytes
            
        Returns:
            Size in bytes
        """
        if mb_value < 0:
            return 0
        return int(mb_value * StorageUnits.BYTES_PER_MB)
    
    @staticmethod
    def gb_to_bytes(gb_value: Union[int, float]) -> int:
        """
        Convert gigabytes to bytes.
        
        Args:
            gb_value: Size in gigabytes
            
        Returns:
            Size in bytes
        """
        if gb_value < 0:
            return 0
        return int(gb_value * StorageUnits.BYTES_PER_GB)
    
    @staticmethod
    def format_size(bytes_value: int, precision: int = 2) -> str:
        """
        Format bytes into human-readable string with appropriate unit.
        
        Args:
            bytes_value: Size in bytes
            precision: Decimal precision for display
            
        Returns:
            Formatted string (e.g., "1.5 MB", "500 KB", "2.3 GB")
        """
        if bytes_value < 0:
            return "0 B"
        
        if bytes_value < StorageUnits.BYTES_PER_KB:
            return f"{bytes_value} B"
        
        if bytes_value < StorageUnits.BYTES_PER_MB:
            kb = StorageConverter.bytes_to_kb(bytes_value, precision)
            return f"{kb} KB"
        
        if bytes_value < StorageUnits.BYTES_PER_GB:
            mb = StorageConverter.bytes_to_mb(bytes_value, precision)
            return f"{mb} MB"
        
        gb = StorageConverter.bytes_to_gb(bytes_value, precision)
        return f"{gb} GB"


class StorageCalculator:
    """
    Business logic for storage-related calculations.
    
    Separates calculation logic from model layer following
    Single Responsibility Principle.
    """
    
    @staticmethod
    def calculate_percentage_used(
        used_bytes: int,
        max_mb: int
    ) -> float:
        """
        Calculate percentage of storage used.
        
        Args:
            used_bytes: Storage used in bytes
            max_mb: Maximum storage allowed in MB
            
        Returns:
            Percentage of storage used (0-100)
        """
        if max_mb <= 0:
            return 0.0
        
        used_mb = StorageConverter.bytes_to_mb(used_bytes)
        percentage = (used_mb / max_mb) * 100
        return round(percentage, 2)
    
    @staticmethod
    def has_available_space(
        current_bytes: int,
        additional_bytes: int,
        max_mb: int
    ) -> bool:
        """
        Check if additional storage can be allocated.
        
        Args:
            current_bytes: Current storage used in bytes
            additional_bytes: Additional bytes to allocate
            max_mb: Maximum storage allowed in MB
            
        Returns:
            True if space is available, False otherwise
        """
        total_after = current_bytes + additional_bytes
        max_bytes = StorageConverter.mb_to_bytes(max_mb)
        return total_after <= max_bytes
    
    @staticmethod
    def get_remaining_bytes(
        used_bytes: int,
        max_mb: int
    ) -> int:
        """
        Calculate remaining storage in bytes.
        
        Args:
            used_bytes: Storage used in bytes
            max_mb: Maximum storage allowed in MB
            
        Returns:
            Remaining bytes available
        """
        max_bytes = StorageConverter.mb_to_bytes(max_mb)
        remaining = max_bytes - used_bytes
        return max(0, remaining)
