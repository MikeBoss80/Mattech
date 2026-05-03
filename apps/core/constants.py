"""
Core Application Constants

This module centralizes all hardcoded values and magic numbers
to follow professional coding standards and facilitate maintenance.
"""
from typing import Final


# ==========================================================
# STORAGE & FILE SIZE CONSTANTS
# ==========================================================

class StorageUnits:
    """Storage unit conversion constants"""
    BYTES_PER_KB: Final[int] = 1024
    BYTES_PER_MB: Final[int] = 1024 * 1024
    BYTES_PER_GB: Final[int] = 1024 * 1024 * 1024
    MB_PER_GB: Final[int] = 1024


class StorageThresholds:
    """Storage usage thresholds for warnings and alerts"""
    WARNING_PERCENTAGE: Final[int] = 75
    CRITICAL_PERCENTAGE: Final[int] = 90


# ==========================================================
# RETRY & TIMEOUT CONSTANTS
# ==========================================================

class RetryConfig:
    """Retry configuration for operations"""
    MAX_RETRIES: Final[int] = 3
    MAX_SLUG_GENERATION_ATTEMPTS: Final[int] = 100


# ==========================================================
# URL & PROTOCOL CONSTANTS
# ==========================================================

class URLProtocols:
    """URL protocol constants"""
    HTTP: Final[str] = 'http'
    HTTPS: Final[str] = 'https'
    DEFAULT_PROTOCOL: Final[str] = HTTPS


# ==========================================================
# DEFAULT VALUES FOR MODELS
# ==========================================================

class BusinessDefaults:
    """Default values for Business model"""
    PLAN: Final[str] = 'basic'
    STATUS: Final[str] = 'trial'
    MAX_PAGES: Final[int] = 10
    MAX_STORAGE_MB: Final[int] = 500
    MAX_USERS: Final[int] = 3
    TRIAL_EXTENSION_DAYS: Final[int] = 15


class ThemeDefaults:
    """Default values for Theme model"""
    VERSION: Final[str] = '1.0.0'
    AUTHOR: Final[str] = 'MatTech'


class PageDefaults:
    """Default values for Page model"""
    LAYOUT: Final[str] = 'default'
    STATUS: Final[str] = 'draft'
    VERSION: Final[int] = 1


class ComponentDefaults:
    """Default values for Component model"""
    CATEGORY: Final[str] = 'other'
    REQUIRED_PLAN: Final[str] = 'basic'


# ==========================================================
# TIMEZONE & LOCALIZATION CONSTANTS
# ==========================================================

class LocalizationDefaults:
    """Default localization settings"""
    TIMEZONE: Final[str] = 'America/Mexico_City'
    LANGUAGE_CODE: Final[str] = 'es'
    COUNTRY_CODE: Final[str] = 'MX'


# ==========================================================
# ADMIN UI CONSTANTS
# ==========================================================

class AdminUIConfig:
    """Admin UI configuration constants"""
    DEFAULT_LIST_PER_PAGE: Final[int] = 25
    EMPTY_VALUE_DISPLAY: Final[str] = '-'


class AdminUIColors:
    """Admin UI color codes for visual indicators"""
    OK: Final[str] = 'green'
    WARN: Final[str] = 'orange'
    CRITICAL: Final[str] = 'red'
    INFO: Final[str] = 'blue'
    MUTED: Final[str] = 'gray'


# ==========================================================
# CACHE TIMEOUT CONSTANTS
# ==========================================================

class CacheTimeouts:
    """Cache timeout durations in seconds"""
    ONE_MINUTE: Final[int] = 60
    FIVE_MINUTES: Final[int] = 300
    FIFTEEN_MINUTES: Final[int] = 900
    ONE_HOUR: Final[int] = 3600
    ONE_DAY: Final[int] = 86400
    ONE_WEEK: Final[int] = 604800
    ONE_MONTH: Final[int] = 2592000


# ==========================================================
# VALIDATION CONSTANTS
# ==========================================================

class ValidationLimits:
    """Validation limits for various fields"""
    MIN_PASSWORD_LENGTH: Final[int] = 8
    MAX_FILENAME_LENGTH: Final[int] = 255
    MAX_SLUG_LENGTH: Final[int] = 255
    MAX_EMAIL_LENGTH: Final[int] = 254
    MAX_URL_LENGTH: Final[int] = 2048
    MAX_META_DESCRIPTION_LENGTH: Final[int] = 160
    MAX_SEO_TITLE_LENGTH: Final[int] = 70


# ==========================================================
# LOGGING CONSTANTS
# ==========================================================

class LoggingConfig:
    """Logging configuration constants"""
    MAX_LOG_FILE_SIZE_MB: Final[int] = 10
    MAX_LOG_BACKUP_COUNT: Final[int] = 5
