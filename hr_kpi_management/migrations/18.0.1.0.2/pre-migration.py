# -*- coding: utf-8 -*-

def migrate(cr, version):
    """
    Pre-migration script to prepare for active field conversion
    """
    
    try:
        print("Pre-migration: Preparing for active field conversion...")
        
        # Clear any cached queries that might reference the old boolean active field
        cr.execute("DELETE FROM ir_attachment WHERE res_model IN ('kpi.metric', 'kpi.template') AND name LIKE '%cache%'")
        
        # Drop any indexes on the active column to avoid conflicts
        cr.execute("""
            SELECT indexname FROM pg_indexes 
            WHERE tablename IN ('kpi_metric', 'kpi_template') 
            AND indexdef LIKE '%active%'
        """)
        
        indexes = cr.fetchall()
        for (index_name,) in indexes:
            try:
                cr.execute(f"DROP INDEX IF EXISTS {index_name}")
                print(f"Dropped index: {index_name}")
            except Exception as e:
                print(f"Could not drop index {index_name}: {e}")
        
        # Commit the pre-migration changes
        cr.commit()
        print("Pre-migration completed successfully")
        
    except Exception as e:
        print(f"Pre-migration error: {e}")
        # Don't fail the migration
        pass
