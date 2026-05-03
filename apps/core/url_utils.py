"""
URL Utilities

Centralized utilities for URL construction and manipulation
following professional standards and DRY principles.
"""
from typing import Optional
from django.conf import settings
from apps.core.constants import URLProtocols


class URLBuilder:
    """
    Utility class for building URLs consistently across the application.
    
    Centralizes URL construction logic to avoid hardcoded protocols
    and ensure consistency.
    """
    
    @staticmethod
    def build_url(
        domain: str,
        path: str = '',
        protocol: Optional[str] = None,
        include_trailing_slash: bool = True
    ) -> str:
        """
        Build a complete URL from domain and path.
        
        Args:
            domain: Domain name (e.g., "example.com")
            path: URL path (e.g., "/about")
            protocol: Protocol to use (http/https). Uses settings default if None
            include_trailing_slash: Whether to add trailing slash
            
        Returns:
            Complete URL string
            
        Example:
            >>> URLBuilder.build_url("example.com", "/about")
            "https://example.com/about/"
        """
        if protocol is None:
            protocol = URLBuilder.get_default_protocol()
        
        # Remove protocol from domain if present
        domain = domain.replace('http://', '').replace('https://', '')
        
        # Clean up path
        path = path.strip()
        if path and not path.startswith('/'):
            path = f"/{path}"
        
        # Build URL
        url = f"{protocol}://{domain}{path}"
        
        # Add trailing slash if needed
        if include_trailing_slash and not url.endswith('/'):
            url += '/'
        
        return url
    
    @staticmethod
    def build_domain_url(domain: str, protocol: Optional[str] = None) -> str:
        """
        Build URL for a domain (without path).
        
        Args:
            domain: Domain name
            protocol: Protocol to use. Uses settings default if None
            
        Returns:
            Complete domain URL
            
        Example:
            >>> URLBuilder.build_domain_url("example.com")
            "https://example.com"
        """
        if protocol is None:
            protocol = URLBuilder.get_default_protocol()
        
        # Remove protocol from domain if present
        domain = domain.replace('http://', '').replace('https://', '')
        
        return f"{protocol}://{domain}"
    
    @staticmethod
    def get_default_protocol() -> str:
        """
        Get the default protocol based on environment settings.
        
        Returns:
            Protocol string ('http' or 'https')
        """
        # Use HTTPS in production, HTTP in debug mode
        if getattr(settings, 'DEBUG', False):
            return URLProtocols.HTTP
        return URLProtocols.HTTPS
    
    @staticmethod
    def build_subdomain_url(
        subdomain: str,
        base_domain: Optional[str] = None,
        path: str = '',
        protocol: Optional[str] = None
    ) -> str:
        """
        Build URL with subdomain.
        
        Args:
            subdomain: Subdomain part
            base_domain: Base domain. Uses settings if None
            path: URL path
            protocol: Protocol to use. Uses settings default if None
            
        Returns:
            Complete URL with subdomain
            
        Example:
            >>> URLBuilder.build_subdomain_url("blog", "example.com")
            "https://blog.example.com"
        """
        if base_domain is None:
            base_domain = settings.MATTECH_SETTINGS.get('SITE_DOMAIN', 'mattech.com')
        
        full_domain = f"{subdomain}.{base_domain}"
        return URLBuilder.build_url(full_domain, path, protocol)
    
    @staticmethod
    def is_secure_url(url: str) -> bool:
        """
        Check if URL uses HTTPS protocol.
        
        Args:
            url: URL to check
            
        Returns:
            True if URL uses HTTPS
        """
        return url.startswith(f"{URLProtocols.HTTPS}://")
    
    @staticmethod
    def get_domain_from_url(url: str) -> str:
        """
        Extract domain from complete URL.
        
        Args:
            url: Complete URL
            
        Returns:
            Domain name without protocol or path
            
        Example:
            >>> URLBuilder.get_domain_from_url("https://example.com/path")
            "example.com"
        """
        # Remove protocol
        url = url.replace('https://', '').replace('http://', '')
        
        # Remove path
        if '/' in url:
            url = url.split('/')[0]
        
        return url
