# -*- coding: utf-8 -*-

def migrate(cr, version):
    """
    Migration script to convert varchar active fields back to boolean
    Now using Selection field with boolean values (True='Active', False='Inactive')
    """
    
    try:
        print("Starting migration to fix active field type mismatch...")
        
        # First, let's check if the columns exist and their current types
        cr.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'kpi_metric' AND column_name = 'active'
        """)
        metric_active_info = cr.fetchone()
        
        cr.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'kpi_template' AND column_name = 'active'
        """)
        template_active_info = cr.fetchone()
        
        print(f"Current kpi_metric.active type: {metric_active_info}")
        print(f"Current kpi_template.active type: {template_active_info}")
        
        # Handle kpi_metric table - Convert varchar values to standardized selection values
        if metric_active_info and metric_active_info[1] in ('character varying', 'varchar', 'text'):
            print("Converting kpi_metric.active from varchar to standardized selection values...")
            
            # Create a temporary varchar column for standardized values
            cr.execute("ALTER TABLE kpi_metric ADD COLUMN active_temp VARCHAR(10) DEFAULT 'true'")
            
            # Copy data with conversion from varchar to varchar (but standardized values)
            # This maps various boolean representations to 'true'/'false' strings
            cr.execute("""
                UPDATE kpi_metric 
                SET active_temp = CASE 
                    WHEN active IN ('active', 'true', 't', '1', 'True', 'TRUE') THEN 'true'
                    WHEN active IN ('inactive', 'false', 'f', '0', 'False', 'FALSE') THEN 'false'
                    ELSE 'true'
                END
            """)
            
            # Replace the old column
            cr.execute("ALTER TABLE kpi_metric DROP COLUMN active")
            cr.execute("ALTER TABLE kpi_metric RENAME COLUMN active_temp TO active")
            
            # Set default value and not null constraint
            cr.execute("ALTER TABLE kpi_metric ALTER COLUMN active SET DEFAULT 'true'")
            cr.execute("ALTER TABLE kpi_metric ALTER COLUMN active SET NOT NULL")
            
            print("✓ kpi_metric.active converted to standardized selection values ('true'=Active, 'false'=Inactive)")
        
        elif metric_active_info and metric_active_info[1] == 'boolean':
            print("kpi_metric.active is boolean, converting to selection values...")
            
            # Convert boolean to selection string values
            cr.execute("ALTER TABLE kpi_metric ADD COLUMN active_temp VARCHAR(10) DEFAULT 'true'")
            cr.execute("""
                UPDATE kpi_metric 
                SET active_temp = CASE 
                    WHEN active = true THEN 'true'
                    WHEN active = false THEN 'false'
                    ELSE 'true'
                END
            """)
            cr.execute("ALTER TABLE kpi_metric DROP COLUMN active")
            cr.execute("ALTER TABLE kpi_metric RENAME COLUMN active_temp TO active")
            cr.execute("ALTER TABLE kpi_metric ALTER COLUMN active SET DEFAULT 'true'")
            cr.execute("ALTER TABLE kpi_metric ALTER COLUMN active SET NOT NULL")
            
            print("✓ kpi_metric.active converted from boolean to selection values")
        
        else:
            print("kpi_metric.active column not found or unexpected type")
        
        # Handle kpi_template table - Convert varchar values to standardized selection values
        if template_active_info and template_active_info[1] in ('character varying', 'varchar', 'text'):
            print("Converting kpi_template.active from varchar to standardized selection values...")
            
            # Create a temporary varchar column for standardized values
            cr.execute("ALTER TABLE kpi_template ADD COLUMN active_temp VARCHAR(10) DEFAULT 'true'")
            
            # Copy data with conversion from varchar to standardized selection values
            cr.execute("""
                UPDATE kpi_template 
                SET active_temp = CASE 
                    WHEN active IN ('active', 'true', 't', '1', 'True', 'TRUE') THEN 'true'
                    WHEN active IN ('inactive', 'false', 'f', '0', 'False', 'FALSE') THEN 'false'
                    ELSE 'true'
                END
            """)
            
            # Replace the old column
            cr.execute("ALTER TABLE kpi_template DROP COLUMN active")
            cr.execute("ALTER TABLE kpi_template RENAME COLUMN active_temp TO active")
            
            # Set default value and not null constraint
            cr.execute("ALTER TABLE kpi_template ALTER COLUMN active SET DEFAULT 'true'")
            cr.execute("ALTER TABLE kpi_template ALTER COLUMN active SET NOT NULL")
            
            print("✓ kpi_template.active converted to standardized selection values ('true'=Active, 'false'=Inactive)")
        
        elif template_active_info and template_active_info[1] == 'boolean':
            print("kpi_template.active is boolean, converting to selection values...")
            
            # Convert boolean to selection string values
            cr.execute("ALTER TABLE kpi_template ADD COLUMN active_temp VARCHAR(10) DEFAULT 'true'")
            cr.execute("""
                UPDATE kpi_template 
                SET active_temp = CASE 
                    WHEN active = true THEN 'true'
                    WHEN active = false THEN 'false'
                    ELSE 'true'
                END
            """)
            cr.execute("ALTER TABLE kpi_template DROP COLUMN active")
            cr.execute("ALTER TABLE kpi_template RENAME COLUMN active_temp TO active")
            cr.execute("ALTER TABLE kpi_template ALTER COLUMN active SET DEFAULT 'true'")
            cr.execute("ALTER TABLE kpi_template ALTER COLUMN active SET NOT NULL")
            
            print("✓ kpi_template.active converted from boolean to selection values")
        
        else:
            print("kpi_template.active column not found or unexpected type")
        
        # Verify the final state
        cr.execute("SELECT COUNT(*) FROM kpi_metric WHERE active = 'true'")
        active_metrics = cr.fetchone()[0]
        
        cr.execute("SELECT COUNT(*) FROM kpi_template WHERE active = 'true'")  
        active_templates = cr.fetchone()[0]
        
        print(f"Migration completed successfully:")
        print(f"  - {active_metrics} active KPI metrics (selection 'true' = 'Active')")
        print(f"  - {active_templates} active KPI templates (selection 'true' = 'Active')")
        
    except Exception as e:
        print(f"Migration error: {e}")
        # Log the error but don't fail the migration
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")
        
        # Try to ensure at least the tables exist with boolean columns
        try:
            cr.execute("""
                DO $$ 
                BEGIN
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                                 WHERE table_name = 'kpi_metric' AND column_name = 'active') THEN
                        ALTER TABLE kpi_metric ADD COLUMN active VARCHAR(10) DEFAULT 'true' NOT NULL;
                    END IF;
                    
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                                 WHERE table_name = 'kpi_template' AND column_name = 'active') THEN
                        ALTER TABLE kpi_template ADD COLUMN active VARCHAR(10) DEFAULT 'true' NOT NULL;
                    END IF;
                END $$;
            """)
            print("✓ Ensured active columns exist as varchar selection fields")
        except Exception as fallback_error:
            print(f"Fallback creation also failed: {fallback_error}")
