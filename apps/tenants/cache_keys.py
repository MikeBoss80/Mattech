"""
Cache keys for tenant-related data
"""


class CacheKeys:
    """Centralized cache key management"""
    
    @staticmethod
    def business_by_slug(slug):
        return f"business:slug:{slug}"
    
    @staticmethod
    def business_by_domain(domain):
        return f"business:domain:{domain}"
    
    @staticmethod
    def business_theme(business_uuid):
        return f"business:theme:{business_uuid}"
    
    @staticmethod
    def page(business_uuid, page_slug):
        return f"page:{business_uuid}:{page_slug}"
    
    @staticmethod
    def menu(business_uuid):
        return f"menu:{business_uuid}"
    
    @staticmethod
    def component(business_uuid, component_slug):
        return f"component:{business_uuid}:{component_slug}"
    
    @staticmethod
    def theme_customization(business_uuid):
        return f"theme:custom:{business_uuid}"
