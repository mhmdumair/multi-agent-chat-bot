import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import get_db_connection
from core.logger import get_logger

logger = get_logger("general_tools")

_cached_catalog = None

def get_full_catalog() -> str:
    """Fetches the complete catalog of packages and services from the database."""
    global _cached_catalog
    if _cached_catalog is not None:
        return _cached_catalog

    conn = get_db_connection()
    if not conn:
        logger.error("[GENERAL_TOOLS] Database connection error in get_full_catalog")
        return "System Error: Cannot connect to database."
        
    cursor = conn.cursor(dictionary=True)
    catalog_str = "--- AVAILABLE PACKAGES ---\n"
    
    try:
        # Fetch Packages
        q1 = "SELECT * FROM packages"
        logger.debug(f"[GENERAL_TOOLS] [SQL_QUERY] {q1}")
        cursor.execute(q1)
        packages = cursor.fetchall()
        logger.debug(f"[GENERAL_TOOLS] [DB_READ] Fetched {len(packages)} packages")
        
        for p in packages:
            catalog_str += f"- {p['name']} (ID: {p['pkg_id']}) | Rs. {p['price']} | {p['data_gb']}GB Data | {p['voice_minutes']} Voice Mins | {p['sms_count']} SMS | Valid for {p['validity_days']} days\n"
            
        catalog_str += "\n--- VALUE ADDED SERVICES (VAS) ---\n"
        
        # Fetch Services
        cursor.execute("SELECT * FROM additional_services")
        services = cursor.fetchall()
        for s in services:
            catalog_str += f"- {s['service_name']} (ID: {s['service_id']}) | Category: {s['category']} | Rs. {s['monthly_rental']}/month\n"
            
        _cached_catalog = catalog_str
        return catalog_str
    except Exception as e:
        return f"Error fetching catalog: {str(e)}"
    finally:
        cursor.close()
        conn.close()
